"""Naturalness of agent skills: n-gram cross-entropy with grouped cross-validation.

Part A of the analysis. Reads the samples built by build_sample.py and, for each sample:
  1. splits each body into prose and fenced code blocks; tokenizes prose, code and the
     front-matter description with a lowercased regex word/punctuation tokenizer
  2. finds near-duplicate bodies with MinHash LSH (Jaccard 0.8, token 5-gram shingles) and
     builds fold groups = connected components over (same repo OR near-duplicate)
  3. runs 10-fold GroupKFold; per fold trains KenLM (modified Kneser-Ney) separately on
     training prose, descriptions and code, and scores held-out documents
  4. baseline (canonical only): bundled reference Markdown files from artifact_siblings vs
     skill bodies, equal training token counts, same English filter / tokenizer / grouped CV

Cross-entropy = mean bits per token over a document (each non-empty line is one KenLM
sentence, scored with <s> and without </s>).

Usage (WSL, conda env with kenlm binaries on PATH):
    python naturalness.py [--db /mnt/e/Downloads2/agent_skills_release.db]
Outputs (out/): naturalness.parquet, naturalness_baseline.parquet, naturalness_groups.csv,
                naturalness_orders.csv, naturalness_baseline.csv, naturalness_code.csv,
                naturalness_summary.md
The database is opened read-only and only used for the baseline.
"""
import argparse
import math
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

import kenlm
import numpy as np
import pandas as pd
from datasketch import MinHash, MinHashLSH
from scipy.stats import mannwhitneyu
from sklearn.model_selection import GroupKFold

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
# all temp files stay on E: (C: must not be used). On Windows %TEMP% is on C:, so use E:\MC-2027\tmp; in WSL
# keep /tmp (the WSL disk is at E:\WSL) because lmplz fails with its temp files on /mnt/e
if sys.platform == "win32":
    TMP = HERE / "tmp"
    TMP.mkdir(exist_ok=True)
    tempfile.tempdir = str(TMP)
SEED = 2027
N_FOLDS = 10
PRIMARY_ORDER = 3
LSH_THRESHOLD = 0.8
SHINGLE = 5
NUM_PERM = 128
SAMPLES = {  # sample name -> (parquet, n-gram orders to fit)
    "canonical": ("sample_canonical.parquet", [1, 2, 3, 4, 5]),
    "skills-dir": ("sample_skillsdir.parquet", [PRIMARY_ORDER]),
}
FIELDS = ["prose", "desc", "code"]
LOG2_10 = math.log2(10)

TOKEN_RE = re.compile(r"\w+|[^\w\s]")
FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})[^\n]*\n(.*?)^[ \t]*\1[`~]*[ \t]*$", re.MULTILINE | re.DOTALL)
FRONT_MATTER_RE = re.compile(r"\A﻿?---[ \t]*\r?\n.*?\r?\n---[ \t]*(\r?\n|\Z)", re.DOTALL)

summary_lines = []


def emit(text=""):
    print(text, flush=True)
    summary_lines.append(text)


# ------------------------------------------------------------ tokenization ----
def tokenize_lines(text):
    """Lowercased tokens, one space-joined string per non-empty line."""
    lines = []
    for line in text.splitlines():
        toks = TOKEN_RE.findall(line.lower())
        if toks:
            lines.append(" ".join(toks))
    return lines


def split_body(body):
    """(prose, code): code = contents of closed fenced blocks, prose = the rest."""
    code = [m.group(2) for m in FENCE_RE.finditer(body)]
    prose = FENCE_RE.sub("\n", body)
    return prose, "\n".join(code)


def n_tokens(lines):
    return sum(line.count(" ") + 1 for line in lines)


def prepare(df, body_col="body", desc_col="description"):
    """Add tokenized lines and token counts for prose, desc and code."""
    split = df[body_col].map(split_body)
    df["prose_lines"] = split.map(lambda s: tokenize_lines(s[0]))
    df["code_lines"] = split.map(lambda s: tokenize_lines(s[1]))
    df["desc_lines"] = (df[desc_col].fillna("").map(lambda d: [" ".join(TOKEN_RE.findall(d.lower()))])
                        .map(lambda ls: [l for l in ls if l]))
    for f in FIELDS:
        df[f"{f}_tokens"] = df[f"{f}_lines"].map(n_tokens)
    return df


# ------------------------------------------------------------ leakage groups ----
class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))

    def find(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def union(self, i, j):
        ri, rj = self.find(i), self.find(j)
        if ri != rj:
            self.parent[max(ri, rj)] = min(ri, rj)


def fold_groups(texts, repos):
    """Connected components over (same repo OR MinHash-LSH near-duplicate body)."""
    lsh = MinHashLSH(threshold=LSH_THRESHOLD, num_perm=NUM_PERM)
    hashes = []
    for i, text in enumerate(texts):
        toks = TOKEN_RE.findall(text.lower())
        shingles = {" ".join(toks[k:k + SHINGLE]) for k in range(max(1, len(toks) - SHINGLE + 1))}
        m = MinHash(num_perm=NUM_PERM, seed=SEED)
        m.update_batch([s.encode("utf-8") for s in shingles])
        lsh.insert(str(i), m)
        hashes.append(m)
    uf = UnionFind(len(texts))
    first_of_repo = {}
    for i, r in enumerate(repos):
        uf.union(i, first_of_repo.setdefault(r, i))
    n_pairs = 0
    for i, m in enumerate(hashes):
        for j in lsh.query(m):
            j = int(j)
            if j > i:
                n_pairs += 1
                uf.union(i, j)
    groups = np.array([uf.find(i) for i in range(len(texts))])
    return groups, n_pairs


# ------------------------------------------------------------ language models ----
def tool(name):
    path = shutil.which(name) or str(Path(sys.prefix) / "bin" / name)
    if not Path(path).exists():
        sys.exit(f"KenLM binary '{name}' not found (activate the conda env with kenlm).")
    return path


class ArpaUnigram:
    """Order-1 lmplz model read from its ARPA file (kenlm.Model needs at least a bigram model).
    A unigram score is the sum of log10 p(w), with OOV words scored as <unk>."""

    def __init__(self, arpa_path):
        self.logp = {}
        in_unigrams = False
        with open(arpa_path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line == "\\1-grams:":
                    in_unigrams = True
                elif in_unigrams and line.startswith("\\"):
                    break
                elif in_unigrams and line:
                    parts = line.split("\t")
                    self.logp[parts[1]] = float(parts[0])
        self.unk = self.logp["<unk>"]

    def score(self, line, bos=True, eos=False):
        return sum(self.logp.get(w, self.unk) for w in line.split())


def train_lm(train_path, order, workdir):
    """KenLM modified Kneser-Ney via lmplz; returns (model, method)."""
    arpa, binary = workdir / f"o{order}.arpa", workdir / f"o{order}.bin"
    cmd = [tool("lmplz"), "-o", str(order), "--discount_fallback", "-S", "40%", "-T", str(workdir),
           "--text", str(train_path), "--arpa", str(arpa)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"lmplz failed (order {order}):\n{res.stderr[-2000:]}")
    if order == 1:
        return ArpaUnigram(arpa), "kenlm modified Kneser-Ney (unigram ARPA scored in Python)"
    subprocess.run([tool("build_binary"), str(arpa), str(binary)], check=True, capture_output=True)
    arpa.unlink()
    return kenlm.Model(str(binary)), "kenlm modified Kneser-Ney"


def doc_ce(model, lines):
    """Mean cross-entropy in bits per token (no </s>)."""
    ntok = n_tokens(lines)
    if ntok == 0:
        return np.nan
    log10 = sum(model.score(line, bos=True, eos=False) for line in lines)
    return -log10 / ntok * LOG2_10


def cv_cross_entropy(docs, folds, orders, label):
    """docs: list of line lists; folds: fold id per doc. Returns {order: array of CE}, methods."""
    ce = {o: np.full(len(docs), np.nan) for o in orders}
    methods = set()
    has = np.array([n_tokens(d) > 0 for d in docs])
    for k in range(N_FOLDS):
        train_idx = np.where((folds != k) & has)[0]
        test_idx = np.where((folds == k) & has)[0]
        if len(test_idx) == 0:
            continue
        with tempfile.TemporaryDirectory() as tmp:  # local /tmp: lmplz is slow on /mnt drives
            workdir = Path(tmp)
            train_path = workdir / "train.txt"
            with open(train_path, "w", encoding="utf-8") as fh:
                for i in train_idx:
                    fh.write("\n".join(docs[i]) + "\n")
            for o in orders:
                model, method = train_lm(train_path, o, workdir)
                methods.add((o, method))
                for i in test_idx:
                    ce[o][i] = doc_ce(model, docs[i])
                del model
        print(f"  [{label}] fold {k + 1}/{N_FOLDS} done", flush=True)
    return ce, methods


def assign_folds(groups):
    return GroupKFold(n_splits=N_FOLDS).split(np.zeros(len(groups)), groups=groups)


def fold_ids(groups):
    folds = np.empty(len(groups), dtype=int)
    for k, (_, test) in enumerate(assign_folds(groups)):
        folds[test] = k
    return folds


def rank_biserial(x, y):
    """Mann-Whitney U (two-sided) and rank-biserial r = 2*U_x/(n_x*n_y) - 1 (r > 0: x tends larger)."""
    res = mannwhitneyu(x, y, alternative="two-sided")
    return res.statistic, res.pvalue, 2 * res.statistic / (len(x) * len(y)) - 1


# ------------------------------------------------------------ baseline ----
def load_reference_docs(db, skills):
    """Bundled .md files (not SKILL.md) with stored content, for the skills in the sample."""
    con = sqlite3.connect("file:" + Path(db).as_posix() + "?mode=ro", uri=True)
    con.execute("PRAGMA query_only = ON")
    wanted = set(zip(skills["repo_full_name"], skills["path"]))
    rows = []
    for repo in sorted(skills["repo_full_name"].unique()):
        cur = con.execute("""SELECT repo_full_name, artifact_path, entry_name, content FROM artifact_siblings
                             WHERE repo_full_name = ? AND entry_type = 'file' AND content IS NOT NULL
                               AND lower(entry_name) LIKE '%.md'""", (repo,))
        for r, ap, name, content in cur:
            base = name.rsplit("/", 1)[-1]
            if (r, ap) in wanted and base.lower() != "skill.md":
                rows.append((r, ap, name, content))
    con.close()
    return pd.DataFrame(rows, columns=["repo_full_name", "artifact_path", "entry_name", "content"])


def english_mask(texts):
    """Same English filter as build_sample.py: lingua on prose (>= 20 letters), first 5,000 chars."""
    from lingua import Language, LanguageDetectorBuilder
    detector = LanguageDetectorBuilder.from_all_languages().with_preloaded_language_models().build()
    prose = [split_body(t)[0].strip() for t in texts]
    ok = np.array([len(re.findall(r"[^\W\d_]", p)) >= 20 for p in prose])
    detected = detector.detect_languages_in_parallel_of([p[:5000] for p, k in zip(prose, ok) if k])
    eng = np.zeros(len(texts), dtype=bool)
    eng[np.where(ok)[0]] = [lang == Language.ENGLISH for lang in detected]
    return eng


def subsample_to_tokens(df, target, rng):
    order = rng.permutation(len(df))
    cum = df["prose_tokens"].to_numpy()[order].cumsum()
    keep = order[: int(np.searchsorted(cum, target)) + 1]
    return df.iloc[np.sort(keep)].reset_index(drop=True)


def run_baseline(db, skills):
    emit("## Baseline: skill bodies vs bundled reference Markdown (canonical sample)\n")
    refs = load_reference_docs(db, skills)
    n_raw = len(refs)
    refs["body"] = refs["content"].map(lambda c: FRONT_MATTER_RE.sub("", c or "", count=1))
    refs = refs[english_mask(refs["body"].tolist())].reset_index(drop=True)
    refs["description"] = ""
    refs = prepare(refs)
    refs = refs[refs["prose_tokens"] > 0].reset_index(drop=True)
    sk = skills[skills["prose_tokens"] > 0][["repo_full_name", "path", "body", "prose_lines", "prose_tokens"]]
    sk = sk.reset_index(drop=True)
    t_ref, t_sk = int(refs["prose_tokens"].sum()), int(sk["prose_tokens"].sum())
    rng = np.random.default_rng(SEED)
    target = min(t_ref, t_sk)
    if t_sk > target:
        sk = subsample_to_tokens(sk, target, rng)
    if t_ref > target:
        refs = subsample_to_tokens(refs, target, rng)
    emit(f"Reference .md files found: {n_raw:,}; English with prose: see table. Prose tokens before "
         f"equalizing: skills {t_sk:,}, references {t_ref:,}. Larger corpus subsampled (seed {SEED}) to "
         f"~{target:,} tokens.\n")

    results = []
    for name, d in [("skills", sk), ("references", refs)]:
        groups, n_pairs = fold_groups(d["body"].tolist(), d["repo_full_name"].tolist())
        folds = fold_ids(groups)
        ce, _ = cv_cross_entropy(d["prose_lines"].tolist(), folds, [PRIMARY_ORDER], f"baseline {name}")
        results.append(pd.DataFrame({"corpus": name, "repo_full_name": d["repo_full_name"],
                                     "doc": d.get("entry_name", d.get("path")), "prose_tokens": d["prose_tokens"],
                                     "group": groups, "fold": folds, f"ce_prose_n{PRIMARY_ORDER}": ce[PRIMARY_ORDER]}))
    base = pd.concat(results, ignore_index=True)
    base.to_parquet(OUT / "naturalness_baseline.parquet", index=False)
    col = f"ce_prose_n{PRIMARY_ORDER}"
    x = base.loc[base["corpus"] == "skills", col].dropna()
    y = base.loc[base["corpus"] == "references", col].dropna()
    u, p, r = rank_biserial(x, y)
    tab = pd.DataFrame([
        {"corpus": "skills", "n_docs": len(x), "train_tokens_total": int(base.loc[base.corpus == "skills", "prose_tokens"].sum()),
         "median_ce_bits": x.median()},
        {"corpus": "references", "n_docs": len(y), "train_tokens_total": int(base.loc[base.corpus == "references", "prose_tokens"].sum()),
         "median_ce_bits": y.median()},
    ])
    tab.to_csv(OUT / "naturalness_baseline.csv", index=False)
    emit(tab.to_markdown(index=False, floatfmt=".3f") + "\n")
    emit(f"Mann-Whitney U (skills vs references, order {PRIMARY_ORDER} prose): U = {u:,.0f}, p = {p:.3g}, "
         f"rank-biserial r = {r:.3f} (r > 0: skills have higher cross-entropy).\n")


# ------------------------------------------------------------ main ----
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default="/mnt/e/Downloads2/agent_skills_release.db")
    ap.add_argument("--skip-baseline", action="store_true")
    ap.add_argument("--baseline-only", action="store_true",
                    help="reuse naturalness.parquet and the CV part of naturalness_summary.md")
    args = ap.parse_args()
    np.random.seed(SEED)
    summary_path = OUT / "naturalness_summary.md"

    if args.baseline_only:
        previous = summary_path.read_text(encoding="utf-8").split("## Baseline:")[0].rstrip("\n")
        summary_lines.extend(previous.split("\n") + [""])
        run_baseline(args.db, prepare(pd.read_parquet(OUT / SAMPLES["canonical"][0])))
        summary_path.write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
        return

    emit("# Naturalness (naturalness.py)\n")
    emit(f"Seed {SEED}; {N_FOLDS}-fold GroupKFold; KenLM modified Kneser-Ney (lmplz --discount_fallback); "
         f"MinHash LSH threshold {LSH_THRESHOLD}, {SHINGLE}-token shingles, {NUM_PERM} permutations. "
         "Cross-entropy = mean bits/token per document, lines as sentences, <s> scored, </s> not.\n")

    all_rows, group_rows, order_rows, code_rows, method_rows = [], [], [], [], []
    canonical = None
    for sample, (fname, orders) in SAMPLES.items():
        df = prepare(pd.read_parquet(OUT / fname))
        groups, n_pairs = fold_groups(df["body"].tolist(), df["repo_full_name"].tolist())
        sizes = pd.Series(groups).value_counts()
        group_rows.append({"sample": sample, "n_skills": len(df), "n_repos": df["repo_full_name"].nunique(),
                           "near_duplicate_pairs": n_pairs, "n_groups": len(sizes),
                           "largest_group": int(sizes.max()), "largest_group_pct": 100 * sizes.max() / len(df)})
        df["group"] = groups
        df["fold"] = fold_ids(groups)

        for field in FIELDS:
            ce, methods = cv_cross_entropy(df[f"{field}_lines"].tolist(), df["fold"].to_numpy(), orders,
                                           f"{sample} {field}")
            method_rows += [{"sample": sample, "field": field, "order": o, "method": m} for o, m in sorted(methods)]
            for o in orders:
                df[f"ce_{field}_n{o}"] = ce[o]

        keep = ["repo_full_name", "path", "group", "fold", "prose_tokens", "desc_tokens", "code_tokens"]
        keep += [c for c in df.columns if c.startswith("ce_")]
        all_rows.append(df[keep].assign(sample=sample))

        for field in FIELDS:
            for o in orders:
                for g, d in [("all", df), ("agent", df[df["first_agent"]]), ("human", df[~df["first_agent"]])]:
                    v = d[f"ce_{field}_n{o}"].dropna()
                    order_rows.append({"sample": sample, "field": field, "order": o, "group": g,
                                       "n": len(v), "median_ce": v.median(), "mean_ce": v.mean()})
        v = df[df["code_tokens"] > 0]
        for g, d in [("agent", v[v["first_agent"]]), ("human", v[~v["first_agent"]])]:
            c = d[f"ce_code_n{PRIMARY_ORDER}"].dropna()
            code_rows.append({"sample": sample, "group": g, "n_with_code": len(c),
                              "median_code_tokens": d["code_tokens"].median(), "median_ce_code": c.median()})
        if sample == "canonical":
            canonical = df

    nat = pd.concat(all_rows, ignore_index=True)
    nat.to_parquet(OUT / "naturalness.parquet", index=False)

    emit("## Leakage control: fold groups\n")
    g = pd.DataFrame(group_rows)
    g.to_csv(OUT / "naturalness_groups.csv", index=False)
    emit(g.to_markdown(index=False, floatfmt=".1f") + "\n")

    emit("## Cross-entropy by n-gram order (bits/token, held-out)\n")
    o = pd.DataFrame(order_rows)
    o.to_csv(OUT / "naturalness_orders.csv", index=False)
    wide = o.pivot_table(index=["sample", "field", "order"], columns="group", values="median_ce").reset_index()
    emit("Median cross-entropy per document:\n")
    emit(wide.to_markdown(index=False, floatfmt=".3f") + "\n")
    m = pd.DataFrame(method_rows).drop_duplicates()
    if (m["method"] != "kenlm modified Kneser-Ney").any():
        emit("Note: " + "; ".join(sorted({f"order {r.order}: {r.method}"
                                          for r in m[m["method"] != "kenlm modified Kneser-Ney"].itertuples()})) + "\n")

    emit(f"## Code blocks (order {PRIMARY_ORDER}, reported separately)\n")
    c = pd.DataFrame(code_rows)
    c.to_csv(OUT / "naturalness_code.csv", index=False)
    emit(c.to_markdown(index=False, floatfmt=".3f") + "\n")
    summary_path.write_text("\n".join(summary_lines) + "\n", encoding="utf-8")

    if not args.skip_baseline:
        run_baseline(args.db, canonical)
        summary_path.write_text("\n".join(summary_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
