"""Validation outputs for the naturalness measures and the agent labels.

1. Shuffle test: 1,000 random canonical skills (seed 2027) are rescored with the order-3 prose
   model of the fold that held them out (folds and training docs exactly as in naturalness.py,
   models retrained since naturalness.py does not keep them), once as-is and once with their
   tokens shuffled within the skill (line lengths kept).
2. Extremes: the 20 lowest and 20 highest prose cross-entropy skills -> out/ce_extremes.md.
3. Label validation sheet: 200 random agent-labelled + 200 random human-labelled canonical skills
   -> out/label_validation.csv (rows shuffled; "correct" left empty for manual coding).

Usage (WSL env): python validation.py
Outputs (out/): validation_shuffle.csv, ce_extremes.md, label_validation.csv, validation_summary.md;
adds/replaces the section "## Validation" in results.md.
"""
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

import naturalness as N
from spread import write_results_section

OUT = N.OUT
SEED = 2027
SECTION = "## Validation"
N_SHUFFLE = 1000
N_EXTREME = 20
N_LABEL = 200

summary = []


def emit(text=""):
    print(text, flush=True)
    summary.append(text)


def shuffle_lines(lines, rng):
    """Shuffle all tokens of a document, then cut them back into the original line lengths."""
    lens = [len(l.split(" ")) for l in lines]
    toks = np.array(" ".join(lines).split(" "), dtype=object)[rng.permutation(sum(lens))]
    out, k = [], 0
    for n in lens:
        out.append(" ".join(toks[k:k + n]))
        k += n
    return out


def shuffle_test(d, rng):
    docs = d["prose_lines"].tolist()
    folds = d["fold"].to_numpy()
    has = d["prose_tokens"].to_numpy() > 0
    pick = np.sort(rng.choice(np.where(has)[0], N_SHUFFLE, replace=False))
    shuffled = {i: shuffle_lines(docs[i], rng) for i in pick}
    rows = []
    for k in range(N.N_FOLDS):
        test = [i for i in pick if folds[i] == k]
        if not test:
            continue
        train_idx = np.where((folds != k) & has)[0]
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp)
            train_path = workdir / "train.txt"
            with open(train_path, "w", encoding="utf-8") as fh:
                for i in train_idx:
                    fh.write("\n".join(docs[i]) + "\n")
            model, _ = N.train_lm(train_path, N.PRIMARY_ORDER, workdir)
            for i in test:
                rows.append({"repo_full_name": d["repo_full_name"].iat[i], "path": d["path"].iat[i], "fold": k,
                             "prose_tokens": int(d["prose_tokens"].iat[i]),
                             "ce_stored": d["ce_prose_n3"].iat[i], "ce_rescored": N.doc_ce(model, docs[i]),
                             "ce_shuffled": N.doc_ce(model, shuffled[i])})
            del model
        print(f"  shuffle test: fold {k + 1}/{N.N_FOLDS}", flush=True)
    return pd.DataFrame(rows)


def excerpt(text, n=300):
    return text[:n].replace("~~~", "~ ~ ~")


def extremes(d):
    v = d.dropna(subset=["ce_prose_n3"]).sort_values("ce_prose_n3", kind="stable")
    out = ["# Prose cross-entropy extremes (canonical sample)\n",
           f"KenLM order 3, 10-fold GroupKFold (out/naturalness.parquet), bits/token. {len(v):,} skills with a "
           "prose cross-entropy. Excerpt = first 300 characters of the SKILL.md body (front matter removed).\n"]
    for title, part in [(f"{N_EXTREME} lowest", v.head(N_EXTREME)), (f"{N_EXTREME} highest", v.tail(N_EXTREME)[::-1])]:
        out.append(f"## {title}\n")
        for rank, r in enumerate(part.itertuples(index=False), 1):
            out.append(f"### {rank}. {r.ce_prose_n3:.3f} bits/token, {r.prose_tokens:,} prose tokens\n")
            out.append(f"`{r.repo_full_name}` / `{r.path}`\n")
            out.append("~~~text\n" + excerpt(r.body) + "\n~~~\n")
    (OUT / "ce_extremes.md").write_text("\n".join(out), encoding="utf-8")
    return v.head(N_EXTREME), v.tail(N_EXTREME)


def label_sheet(d, rng):
    agent = d[d["first_agent"]]
    human = d[~d["first_agent"]]
    pick = pd.concat([agent.iloc[np.sort(rng.choice(len(agent), N_LABEL, replace=False))],
                      human.iloc[np.sort(rng.choice(len(human), N_LABEL, replace=False))]])
    pick = pick.iloc[rng.permutation(len(pick))]
    sheet = pd.DataFrame({
        "repo": pick["repo_full_name"], "path": pick["path"], "first_commit_author": pick["first_commit_author"],
        "author_type": pick["first_commit_author_type"], "first_commit_message": pick["first_commit_message"],
        "label": np.where(pick["first_agent"], "agent", "human"), "correct": ""})
    sheet.to_csv(OUT / "label_validation.csv", index=False, encoding="utf-8-sig")
    return sheet


def main():
    np.random.seed(SEED)
    rng = np.random.default_rng(SEED)
    s = pd.read_parquet(OUT / "sample_canonical.parquet")
    nat = pd.read_parquet(OUT / "naturalness.parquet")
    nat = nat[nat["sample"] == "canonical"].drop(columns=["sample", "prose_tokens", "desc_tokens", "code_tokens"])
    d = N.prepare(s.merge(nat, on=["repo_full_name", "path"], how="inner", validate="one_to_one"))
    assert len(d) == len(s)

    emit(SECTION + "\n")
    emit(f"Canonical sample ({len(d):,} skills). Produced by validation.py; seed {SEED}.\n")

    emit("### Shuffle test\n")
    sh = shuffle_test(d, rng)
    sh.to_csv(OUT / "validation_shuffle.csv", index=False)
    diff = (sh["ce_rescored"] - sh["ce_stored"]).abs()
    emit(f"{len(sh):,} random canonical skills with prose tokens, each scored by the order-3 prose model of the fold "
         "that held it out (retrained with the naturalness.py folds and settings), before and after shuffling its "
         f"tokens within the skill (line lengths kept). Max |rescored - stored| cross-entropy: {diff.max():.2e}.\n")
    tab = pd.DataFrame([{"version": "original", "median_ce": sh["ce_rescored"].median(), "mean_ce": sh["ce_rescored"].mean()},
                        {"version": "tokens shuffled", "median_ce": sh["ce_shuffled"].median(),
                         "mean_ce": sh["ce_shuffled"].mean()}])
    emit(tab.to_markdown(index=False, floatfmt=".3f") + "\n")
    emit(f"Skills whose cross-entropy rose after shuffling: {int((sh['ce_shuffled'] > sh['ce_rescored']).sum()):,} "
         f"of {len(sh):,}; median paired difference (shuffled - original): "
         f"{(sh['ce_shuffled'] - sh['ce_rescored']).median():.3f} bits/token.\n")

    emit("### Cross-entropy extremes\n")
    lo, hi = extremes(d)
    emit(f"20 lowest and 20 highest prose cross-entropy skills written to out/ce_extremes.md. Lowest range "
         f"{lo['ce_prose_n3'].min():.3f}-{lo['ce_prose_n3'].max():.3f} bits/token (median prose tokens "
         f"{lo['prose_tokens'].median():.0f}); highest range {hi['ce_prose_n3'].min():.3f}-{hi['ce_prose_n3'].max():.3f} "
         f"(median prose tokens {hi['prose_tokens'].median():.0f}).\n")

    emit("### Label validation sheet\n")
    sheet = label_sheet(d, rng)
    emit(f"out/label_validation.csv: {int((sheet['label'] == 'agent').sum())} agent-labelled and "
         f"{int((sheet['label'] == 'human').sum())} human-labelled skills, drawn at random (seed {SEED}) from the "
         "canonical sample, rows shuffled; column \"correct\" is empty for manual coding.\n")
    (OUT / "validation_summary.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    write_results_section(SECTION, summary)


if __name__ == "__main__":
    main()
