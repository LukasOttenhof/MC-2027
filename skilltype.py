"""Skill-type analysis (v3 sample) on the labels from skilltype_label.py (Ling et al. taxonomy).

1. Counts per major and sub-category; failed or invalid responses by reason.
2. Validation sheet: 200 skills stratified by major category (min(15, n) each, the rest proportional to size by
   largest remainder; seed 2027) -> out/skilltype_validation.csv (never overwritten once my_label has entries).
3. Grouping: major categories, any with < 500 labelled skills merged into "Other" (grouping "major"). If Software
   Engineering is > 60% of labelled skills, also grouping "se_split": the 4 SE sub-categories + "Non-SE".
4. Descriptives per grouping: (a) category x agent with chi-square and Cramer's V; (b) per category n, % near_spread
   > 0, median near_spread among spread skills, % edited (age_days >= 60), median naturalness (= -body CE, v3).
5. Agent gap: RQ1 near_spread (final2 Part 4 frame, all canonical) and RQ2 edits (final2 Part 3 main frame,
   first-version CE) Models A and B with all final-run controls, without and with category as a fixed effect;
   agent OR/RR both ways. LRT for category.
6. Within-category naturalness: the same models with z_body_ce x category (fitted as category + category:z_body_ce,
   which gives one naturalness slope per category); per-category effect per 1 SD of naturalness (ratio = exp(-b)
   for the CE slope b, so > 1 = more natural goes with more spread / edits) with 95% CI; LRT interaction vs
   category main effect only (ML).
All model fits use only skills with a valid label; the "without category" fit uses the same rows.

Usage (WSL env): python skilltype.py
Outputs (out/): skilltype_counts.csv, skilltype_validation.csv, skilltype_<grouping>_*.csv, skilltype_summary.md;
section "## Skill types (Ling et al. taxonomy)" in results.md.
"""
import subprocess

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

import final2_lib as L
import final2_models as M
from skilltype_label import MAJORS, SUBS

OUT = L.OUT
SEED = 2027
MIN_GROUP = 500
SECTION = "## Skill types (Ling et al. taxonomy)"

R_MODELS = r"""
suppressPackageStartupMessages({library(lme4); library(glmmTMB)})
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1]); e <- read.csv(args[2]); stem <- args[3]; fx <- args[4]; ref <- args[5]
prep <- function(f) { f$repo <- factor(f$repo); f$category <- relevel(factor(f$category), ref = ref); f }
d <- prep(d); e <- prep(e)
catch <- function(expr, env) withCallingHandlers(expr,
  warning = function(w) { env$w <- c(env$w, conditionMessage(w)); invokeRestart("muffleWarning") })
fitA <- function(rhs) {
  env <- new.env(); env$w <- character(0)
  m <- catch(glmer(as.formula(paste("any ~", rhs, "+ c_log_age + (1 | repo)")), data = d, family = binomial,
                   control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))), env)
  msgs <- unique(c(env$w, m@optinfo$conv$lme4$messages))
  list(m = m, ok = length(msgs) == 0, note = paste(msgs, collapse = " | "), est = fixef(m),
       se = sqrt(diag(as.matrix(vcov(m)))), n = nrow(d), n_repos = nlevels(droplevels(d$repo)))
}
fitB <- function(rhs) {
  env <- new.env(); env$w <- character(0)
  m <- tryCatch(catch(glmmTMB(as.formula(paste("count ~", rhs, "+ offset(log_age) + (1 | repo)")), data = e,
                              family = truncated_nbinom2, REML = FALSE), env),
                error = function(err) { env$w <- c(env$w, conditionMessage(err)); NULL })
  ok <- !is.null(m) && m$fit$convergence == 0 && isTRUE(m$sdr$pdHess)
  list(m = m, ok = ok, note = paste(unique(env$w), collapse = " | "),
       est = if (is.null(m)) NULL else fixef(m)$cond, se = if (is.null(m)) NULL else sqrt(diag(vcov(m)$cond)),
       n = nrow(e), n_repos = nlevels(droplevels(e$repo)))
}
rhs <- list(no_cat = fx, cat = paste(fx, "+ category"),
            interaction = sub("z_body_ce", "category + category:z_body_ce", fx, fixed = TRUE))
fits <- list()
for (v in names(rhs)) { fits[[paste0("A_", v)]] <- fitA(rhs[[v]]); fits[[paste0("B_", v)]] <- fitB(rhs[[v]]) }
coefs <- do.call(rbind, lapply(names(fits), function(k) {
  f <- fits[[k]]
  if (is.null(f$est)) return(NULL)
  z <- f$est / f$se
  data.frame(model = substr(k, 1, 1), variant = substring(k, 3), term = names(f$est), estimate = f$est, se = f$se,
             p = 2 * pnorm(-abs(z)), converged = f$ok, note = f$note, n = f$n, n_repos = f$n_repos, row.names = NULL)
}))
write.csv(coefs, paste0(stem, "_coefs.csv"), row.names = FALSE)
lrt <- function(model, test, f0, f1) {
  if (is.null(f0$m) || is.null(f1$m)) return(NULL)
  a <- anova(f0$m, f1$m)
  df <- if ("Chi Df" %in% names(a)) a[["Chi Df"]][2] else a$Df[2]
  data.frame(model = model, test = test, chisq = a$Chisq[2], df = df, p = a[["Pr(>Chisq)"]][2],
             converged_both = f0$ok && f1$ok, n = f1$n)
}
write.csv(rbind(lrt("A", "category", fits$A_no_cat, fits$A_cat), lrt("A", "z_body_ce x category", fits$A_cat, fits$A_interaction),
                lrt("B", "category", fits$B_no_cat, fits$B_cat), lrt("B", "z_body_ce x category", fits$B_cat, fits$B_interaction)),
          paste0(stem, "_lrt.csv"), row.names = FALSE)
"""


# ------------------------------------------------------------------ labels and grouping ----
def load_labels():
    lab = pd.read_parquet(OUT / "skilltype_labels.parquet")
    return lab, lab[lab["problem"].isna()].copy()


def label_counts(lab, ok):
    rows = []
    for mid, mname in MAJORS.items():
        n_major = int((ok["major_id"] == mid).sum())
        rows.append({"level": "major", "id": mid, "category": mname, "n": n_major, "pct": 100 * n_major / len(ok)})
        for sid, sname in SUBS.items():
            if sid.split(".")[0] == mid:
                n = int((ok["sub_id"] == sid).sum())
                rows.append({"level": "sub", "id": sid, "category": sname, "n": n, "pct": 100 * n / len(ok)})
    counts = pd.DataFrame(rows)
    reasons = (lab.loc[lab["problem"].notna(), "problem"].str.split(":").str[0] + ": "
               + lab.loc[lab["problem"].notna(), "problem"].str.split(":", n=1).str[1].str.strip().str[:80])
    return counts, reasons.value_counts().rename_axis("reason").reset_index(name="skills")


def groupings(ok):
    """Returns {name: Series of group labels indexed like ok} and the reference level per grouping."""
    n = ok["major_category"].value_counts()
    small = set(n[n < MIN_GROUP].index)
    g = {"major": ok["major_category"].where(~ok["major_category"].isin(small), "Other")}
    se_share = (ok["major_id"] == "1").mean()
    if se_share > 0.60:
        g["se_split"] = ok["sub_category"].where(ok["major_id"] == "1", "Non-SE")
    refs = {k: v.value_counts().index[0] for k, v in g.items()}
    return g, refs, small, se_share


def validation_sheet(ok):
    path = OUT / "skilltype_validation.csv"
    if path.exists():
        old = pd.read_csv(path)
        if old["my_label"].notna().any():
            print(f"{path.name} already has my_label entries; not overwritten")
            return old
    rng = np.random.default_rng(SEED)
    sizes = ok["major_category"].value_counts()
    alloc = {c: min(15, int(n)) for c, n in sizes.items()}
    rest = 200 - sum(alloc.values())
    room = {c: int(sizes[c]) - alloc[c] for c in sizes.index}
    share = {c: rest * room[c] / sum(room.values()) for c in sizes.index}
    extra = {c: min(room[c], int(np.floor(share[c]))) for c in sizes.index}
    for c in sorted(sizes.index, key=lambda c: share[c] - np.floor(share[c]), reverse=True):
        if sum(extra.values()) >= rest:
            break
        if extra[c] < room[c]:
            extra[c] += 1
    picks = []
    for c in sizes.index:
        pool = ok[ok["major_category"] == c].sort_values(["repo_full_name", "path"])
        idx = rng.choice(len(pool), size=alloc[c] + extra[c], replace=False)
        picks.append(pool.iloc[np.sort(idx)])
    sheet = pd.concat(picks)
    sheet = sheet.assign(llm_label=sheet["sub_id"] + " " + sheet["sub_category"] + " (" + sheet["major_category"] + ")",
                         my_label="")
    sheet = sheet[["repo_full_name", "path", "name", "description", "major_category", "sub_category", "llm_label",
                   "my_label"]].sample(frac=1, random_state=SEED)
    sheet.to_csv(path, index=False)
    return sheet


# ------------------------------------------------------------------ descriptives ----
def cramers_v(tab):
    chi2, p, dof, _ = chi2_contingency(tab)
    n = tab.to_numpy().sum()
    return chi2, dof, p, np.sqrt(chi2 / (n * (min(tab.shape) - 1)))


def descriptives(d, gcol):
    tab = pd.crosstab(d[gcol], d["agent"].map({0: "human", 1: "agent"}))[["human", "agent"]]
    chi2, dof, p, v = cramers_v(tab)
    dist = tab.assign(human_pct=100 * tab["human"] / tab["human"].sum(), agent_pct=100 * tab["agent"] / tab["agent"].sum())
    dist = dist.reset_index().rename(columns={gcol: "category"})
    rows = []
    for c, x in d.groupby(gcol):
        spread = x["near_spread"] > 0
        old = x[x["age_days"] >= 60]
        rows.append({"category": c, "n": len(x), "pct_near_spread_gt0": 100 * spread.mean(),
                     "median_near_spread_if_spread": x.loc[spread, "near_spread"].median(),
                     "n_age_ge60": len(old), "pct_edited_age_ge60": 100 * old["edited"].mean(),
                     "median_naturalness": (-x["ce_prose_n3"]).median()})
    per = pd.DataFrame(rows).sort_values("n", ascending=False)
    return dist, (chi2, dof, p, v), per


# ------------------------------------------------------------------ models ----
def fit_category_models(v, any_col, gname, rq, ref):
    stem = OUT / f"skilltype_{gname}_{rq}"
    a, b = L.hurdle_frames(v, any_col, "count", "log_age", ["body_ce", "desc_ce"], "tok")
    cat = v["category"].to_numpy()
    a["category"] = cat
    b["category"] = cat[v["count"].to_numpy() > 0]
    a.to_csv(f"{stem}_dataA.csv", index=False)
    b.to_csv(f"{stem}_dataB.csv", index=False)
    script = OUT / "skilltype_models.R"
    script.write_text(R_MODELS, encoding="utf-8")
    fx = " + ".join(L.CE_TERMS + L.BASE_FX + L.CONTROLS)
    subprocess.run(["Rscript", str(script), f"{stem}_dataA.csv", f"{stem}_dataB.csv", str(stem), fx, ref], check=True)
    coefs = pd.read_csv(f"{stem}_coefs.csv")
    lrt = pd.read_csv(f"{stem}_lrt.csv")
    n_cat = pd.DataFrame({"A": a["category"].value_counts(), "B": b["category"].value_counts()}).fillna(0).astype(int)
    return coefs, lrt, n_cat


def agent_table(coefs):
    x = coefs[(coefs["term"] == "agent") & coefs["variant"].isin(["no_cat", "cat"])].copy()
    x["ratio"] = np.exp(x["estimate"])
    x["ci_low"], x["ci_high"] = np.exp(x["estimate"] - 1.96 * x["se"]), np.exp(x["estimate"] + 1.96 * x["se"])
    w = x.pivot(index="model", columns="variant", values=["ratio", "ci_low", "ci_high", "p", "converged"])
    rows = []
    for m in w.index:
        rows.append({"model": m,
                     "agent_without_category": f"{w.loc[m, ('ratio', 'no_cat')]:.3f} [{w.loc[m, ('ci_low', 'no_cat')]:.3f}, {w.loc[m, ('ci_high', 'no_cat')]:.3f}]",
                     "p_without": w.loc[m, ("p", "no_cat")],
                     "agent_with_category": f"{w.loc[m, ('ratio', 'cat')]:.3f} [{w.loc[m, ('ci_low', 'cat')]:.3f}, {w.loc[m, ('ci_high', 'cat')]:.3f}]",
                     "p_with": w.loc[m, ("p", "cat")],
                     "converged_both": bool(w.loc[m, ("converged", "no_cat")]) and bool(w.loc[m, ("converged", "cat")])})
    return pd.DataFrame(rows)


def naturalness_table(coefs, n_cat):
    x = coefs[(coefs["variant"] == "interaction") & coefs["term"].str.match(r"^category.*:z_body_ce$")].copy()
    x["category"] = x["term"].str.replace(r"^category", "", regex=True).str.replace(r":z_body_ce$", "", regex=True)
    # naturalness = -CE: per 1 SD of naturalness the log-ratio is -b
    x["ratio"] = np.exp(-x["estimate"])
    x["ci_low"], x["ci_high"] = np.exp(-x["estimate"] - 1.96 * x["se"]), np.exp(-x["estimate"] + 1.96 * x["se"])
    x["n"] = [int(n_cat.loc[c, m]) for c, m in zip(x["category"], x["model"])]
    return x[["model", "category", "n", "ratio", "ci_low", "ci_high", "p", "converged"]].sort_values(["model", "n"], ascending=[True, False])


def main():
    lab, ok = load_labels()
    lines = [SECTION, "",
             "Labels: Ling et al. (arXiv 2602.08004) taxonomy, 6 major / 20 sub-categories; their Figure 14 prompt "
             "verbatim (LaTeX source; skill name + description as input); claude-haiku-4-5, temperature 0, structured "
             "JSON output (skilltype_label.py; responses cached in out/skilltype_cache/). Naturalness = -body CE; all "
             "naturalness effects are per 1 SD of naturalness, so > 1 = more natural goes with more spread / edits.", ""]

    # 1. counts
    counts, reasons = label_counts(lab, ok)
    counts.to_csv(OUT / "skilltype_counts.csv", index=False)
    lines += ["### 1. Labels", "",
              f"Skills: {len(lab):,}. Valid labels: {len(ok):,}. Failed or invalid: {len(lab) - len(ok):,}.", ""]
    if len(reasons):
        lines += [L.md(reasons), ""]
    lines += [L.md(counts.assign(pct=counts["pct"].round(1)), floatfmt=".1f"), ""]

    # 2. validation sheet
    sheet = validation_sheet(ok)
    lines += ["### 2. Validation sheet", "",
              f"out/skilltype_validation.csv: {len(sheet)} skills, stratified by major category (seed {SEED}); fill in "
              "my_label.", "", L.md(sheet["major_category"].value_counts().rename_axis("major_category").reset_index(name="skills")), ""]

    # 3. grouping
    g, refs, small, se_share = groupings(ok)
    lines += ["### 3. Grouping for models", "",
              f"Major categories with < {MIN_GROUP} labelled skills merged into \"Other\": "
              f"{', '.join(sorted(small)) or 'none'}. Software Engineering share: {100 * se_share:.1f}%"
              + (" (> 60%, so the se_split grouping is also reported: 4 SE sub-categories + Non-SE)." if "se_split" in g
                 else " (<= 60%, so no SE split)."), ""]

    d = M.load()
    for gname, grp in g.items():
        dg = d.merge(ok[["repo_full_name", "path"]].assign(category=grp.to_numpy()), on=["repo_full_name", "path"],
                     validate="one_to_one")
        title = {"major": "major categories", "se_split": "SE sub-categories + Non-SE"}[gname]
        lines += [f"### Grouping: {title} (reference level in models: {refs[gname]})", ""]

        # 4. descriptives
        dist, (chi2, dof, p, v), per = descriptives(dg, "category")
        dist.to_csv(OUT / f"skilltype_{gname}_agent_dist.csv", index=False)
        per.to_csv(OUT / f"skilltype_{gname}_per_category.csv", index=False)
        lines += ["#### 4a. Category distribution, agent vs human", "",
                  L.md(dist, floatfmt=".1f"), "",
                  f"Chi-square = {chi2:.1f}, df = {dof}, p = {p:.3g}; Cramer's V = {v:.3f}.", "",
                  "#### 4b. Per category", "",
                  "near_spread over all labelled v3 skills; % edited among age_days >= 60; naturalness = -body CE "
                  "(v3, current text).", "", L.md(per, floatfmt=".3g"), ""]

        # 5 + 6. models
        frames = {"rq1_near_spread": (M.rq1_frame(dg, "near_spread"), "any_spread"),
                  "rq2_edits": (M.rq2_frame(dg), "edited")}
        for rq, (vf, any_col) in frames.items():
            label = {"rq1_near_spread": "RQ1 near_spread (all canonical, final2 Part 4 frame)",
                     "rq2_edits": "RQ2 edits (final2 Part 3 main frame, first-version CE)"}[rq]
            print(f"{gname} {rq}: {len(vf):,} rows", flush=True)
            coefs, lrt, n_cat = fit_category_models(vf, any_col, gname, rq, refs[gname])
            at = agent_table(coefs)
            nt = naturalness_table(coefs, n_cat)
            at.to_csv(OUT / f"skilltype_{gname}_{rq}_agent.csv", index=False)
            nt.to_csv(OUT / f"skilltype_{gname}_{rq}_naturalness.csv", index=False)
            notes = coefs.loc[coefs["note"].notna() & (coefs["note"] != ""), ["model", "variant", "note"]].drop_duplicates()
            lines += [f"#### {label}", "",
                      f"Model A n = {int(coefs.loc[coefs['model'] == 'A', 'n'].iloc[0]):,}; Model B n = "
                      f"{int(coefs.loc[coefs['model'] == 'B', 'n'].iloc[0]):,}.", "",
                      "5. Agent coefficient (OR for A, RR for B; 95% CI) without and with category:", "", L.md(at), "",
                      "6. Naturalness effect within each category (per 1 SD of naturalness; z_body_ce x category model):",
                      "", L.md(nt), "", "LRTs (category vs none; interaction vs category main effect only):", "",
                      L.md(lrt), ""]
            if len(notes):
                lines += ["Fit notes:", "", L.md(notes), ""]

    (OUT / "skilltype_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    L.write_section(SECTION, lines)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
