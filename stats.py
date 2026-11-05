"""Statistics for the agent-skills naturalness study (Part B).

Inputs (out/): sample_canonical.parquet, sample_skillsdir.parquet (build_sample.py),
               naturalness.parquet (naturalness.py)

Samples: primary = canonical with copy_count == 1; sensitivity = all canonical,
canonical with batch_size < 10, skills-dir.

RQ1 (agent vs developer naturalness), for body prose and description separately:
  - one value per first commit (median cross-entropy): Mann-Whitney U + rank-biserial r,
    TOST equivalence on r with bounds +-0.1 (DeLong standard error)
  - mixed linear model on skills: ce ~ agent + log(tokens) + month + (1 | repo), lme4::lmer
    (out/rq1_mixed.R; statsmodels MixedLM gave singular fits on this data)
RQ2 (naturalness vs editing, age_days >= 60), fitted in R (written to out/rq2_models.R):
  - Model 1: glmer edited ~ z(body_ce) + z(desc_ce) + agent + log(tokens) + log(age_days)
             + log(stars) + has_scripts + (1 | repo), binomial
  - Model 2: edited only, commit_count - 1 ~ same predictors, offset(log(age_days)),
             glmmTMB nbinom2 + (1 | repo); if not converged, MASS::glm.nb with repo-clustered SEs.
             The clustered glm.nb is always reported as a check (not in the Holm family).
Holm correction within each sample over the 10 tests listed in TESTS.

Usage (WSL, conda env with R + lme4/glmmTMB/sandwich): python stats.py
Outputs (out/): results.md, stats_*.csv, fig_violin_ce.png, fig_pred_edit.png
"""
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu, norm, rankdata
from statsmodels.stats.multitest import multipletests

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SEED = 2027
ORDER = 3
TOST_BOUND = 0.1
ALPHA = 0.05
COMMIT_KEY = ["repo_full_name", "first_commit_at", "first_commit_author", "first_commit_message"]
FIELDS = {"prose": "body prose", "desc": "description"}
SAMPLE_ORDER = ["primary", "all_canonical", "canonical_batch_lt10", "skills_dir"]
SAMPLE_LABEL = {
    "primary": "canonical, copy_count == 1 (primary)",
    "all_canonical": "canonical, all",
    "canonical_batch_lt10": "canonical, batch_size < 10",
    "skills_dir": "skills-dir, all",
}
RQ2_TERMS = ["z_body_ce", "z_desc_ce"]

lines = []


def emit(text=""):
    print(text, flush=True)
    lines.append(text)


def md(df, floatfmt=".3f"):
    return df.to_markdown(index=False, floatfmt=floatfmt)


# ------------------------------------------------------------------ data ----
def load_samples():
    nat = pd.read_parquet(OUT / "naturalness.parquet")
    frames = {}
    for loc, fname in [("canonical", "sample_canonical.parquet"), ("skills-dir", "sample_skillsdir.parquet")]:
        s = pd.read_parquet(OUT / fname)
        n = nat[nat["sample"] == loc].drop(columns=["sample"])
        d = s.merge(n, on=["repo_full_name", "path"], how="inner", validate="one_to_one")
        assert len(d) == len(s), f"naturalness.parquet does not cover all {loc} skills"
        d["agent"] = d["first_agent"].astype(int)
        d["month"] = pd.to_datetime(d["first_commit_at"], utc=True).dt.strftime("%Y-%m")
        d["body_ce"] = d["prose_ce"] = d[f"ce_prose_n{ORDER}"]
        d["desc_ce"] = d[f"ce_desc_n{ORDER}"]
        frames[loc] = d
    can = frames["canonical"]
    return {
        "primary": can[can["copy_count"] == 1].copy(),
        "all_canonical": can.copy(),
        "canonical_batch_lt10": can[can["batch_size"] < 10].copy(),
        "skills_dir": frames["skills-dir"].copy(),
    }


def sample_sizes(samples):
    rows = []
    for name in SAMPLE_ORDER:
        d = samples[name]
        rows.append({"sample": SAMPLE_LABEL[name], "skills": len(d), "agent": int(d["agent"].sum()),
                     "human": int((1 - d["agent"]).sum()), "first_commits": d.groupby(COMMIT_KEY).ngroups,
                     "repos": d["repo_full_name"].nunique(), "age_days>=60": int((d["age_days"] >= 60).sum()),
                     "with body_ce": int(d["body_ce"].notna().sum()), "with desc_ce": int(d["desc_ce"].notna().sum())})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ RQ1 ----
def delong_r(x, y):
    """Rank-biserial r = 2*AUC - 1 for x vs y, with DeLong standard error."""
    nx, ny = len(x), len(y)
    allr = rankdata(np.concatenate([x, y]))
    vx = (allr[:nx] - rankdata(x)) / ny          # placement of each x among y
    vy = 1 - (allr[nx:] - rankdata(y)) / nx      # placement of each y among x
    auc = vx.mean()
    var = vx.var(ddof=1) / nx + vy.var(ddof=1) / ny
    return 2 * auc - 1, 2 * np.sqrt(var)


def rq1_tests(d, field):
    col = f"{field}_ce"
    v = d.dropna(subset=[col])
    commits = v.groupby(COMMIT_KEY).agg(ce=(col, "median"), agent=("agent", "first"),
                                        agent_nunique=("agent", "nunique")).reset_index()
    assert (commits["agent_nunique"] == 1).all()
    x = commits.loc[commits["agent"] == 1, "ce"].to_numpy()
    y = commits.loc[commits["agent"] == 0, "ce"].to_numpy()
    mw = mannwhitneyu(x, y, alternative="two-sided")
    r, se = delong_r(x, y)
    p_lower = 1 - norm.cdf((r + TOST_BOUND) / se)   # H0: r <= -bound
    p_upper = norm.cdf((r - TOST_BOUND) / se)       # H0: r >= +bound
    out = [
        {"test": f"RQ1 {field} Mann-Whitney", "estimate": r, "ci_low": r - 1.96 * se, "ci_high": r + 1.96 * se,
         "p": mw.pvalue, "stat": mw.statistic, "n_agent": len(x), "n_human": len(y),
         "median_agent": np.median(x), "median_human": np.median(y), "unit": "rank-biserial r (agent > human)"},
        {"test": f"RQ1 {field} TOST |r|<{TOST_BOUND}", "estimate": r, "ci_low": r - 1.645 * se,
         "ci_high": r + 1.645 * se, "p": max(p_lower, p_upper), "stat": np.nan, "n_agent": len(x),
         "n_human": len(y), "median_agent": np.median(x), "median_human": np.median(y),
         "unit": "r, 90% CI; p < alpha = equivalent"},
    ]
    return out, commits


R_RQ1_SCRIPT = r"""
suppressPackageStartupMessages(library(lme4))
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1]); d$month <- factor(d$month); d$repo <- factor(d$repo)
warn <- character(0)
m <- withCallingHandlers(lmer(ce ~ agent + log_tokens + month + (1 | repo), data = d, REML = TRUE),
                         warning = function(w) { warn <<- c(warn, conditionMessage(w)); invokeRestart("muffleWarning") })
msgs <- c(warn, m@optinfo$conv$lme4$messages)
b <- fixef(m); se <- sqrt(diag(as.matrix(vcov(m))))
out <- data.frame(term = names(b), estimate = b, se = se, z = b / se, p = 2 * pnorm(-abs(b / se)),
                  converged = length(msgs) == 0, singular = isSingular(m),
                  repo_sd = attr(VarCorr(m)$repo, "stddev"), resid_sd = sigma(m),
                  note = paste(msgs, collapse = " | "), row.names = NULL)
write.csv(out, args[2], row.names = FALSE)
"""


def rq1_mixed(d, field, name):
    """lme4::lmer ce ~ agent + log(tokens) + month + (1 | repo); Wald z for agent."""
    col, tok = f"{field}_ce", f"{field}_tokens"
    v = d.dropna(subset=[col])
    v = v[v[tok] > 0]
    stem = OUT / f"stats_rq1_mixed_{field}_{name}"
    pd.DataFrame({"ce": v[col], "agent": v["agent"], "log_tokens": np.log(v[tok]), "month": v["month"],
                  "repo": v["repo_full_name"]}).to_csv(f"{stem}_data.csv", index=False)
    script = OUT / "rq1_mixed.R"
    script.write_text(R_RQ1_SCRIPT, encoding="utf-8")
    subprocess.run(["Rscript", str(script), f"{stem}_data.csv", f"{stem}_coefs.csv"], check=True)
    fit = pd.read_csv(f"{stem}_coefs.csv")
    a = fit.set_index("term").loc["agent"]
    note = f"repo sd {a['repo_sd']:.3f}, residual sd {a['resid_sd']:.3f}, singular={a['singular']}"
    if isinstance(a["note"], str) and a["note"]:
        note += f"; {a['note']}"
    return {"test": f"RQ1 {field} mixed model (agent)", "estimate": a["estimate"],
            "ci_low": a["estimate"] - 1.96 * a["se"], "ci_high": a["estimate"] + 1.96 * a["se"], "p": a["p"],
            "stat": a["z"], "n_agent": int(v["agent"].sum()), "n_human": int((1 - v["agent"]).sum()),
            "median_agent": np.nan, "median_human": np.nan, "unit": "bits/token (agent - human)",
            "converged": bool(a["converged"]), "notes": note, "n_repos": v["repo_full_name"].nunique()}


# ------------------------------------------------------------------ RQ2 ----
R_SCRIPT = r"""
suppressPackageStartupMessages({library(lme4); library(glmmTMB); library(MASS); library(sandwich); library(lmtest)})
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1]); stem <- args[2]
d$repo <- factor(d$repo)
fx <- "z_body_ce + z_desc_ce + agent + log_tokens + log_stars + has_scripts"
wald <- function(est, se, model, method, converged, note) {
  z <- est / se
  data.frame(model = model, term = names(est), estimate = est, se = se, z = z, p = 2 * pnorm(-abs(z)),
             method = method, converged = converged, note = note, row.names = NULL)
}

# Model 1: mixed-effects logistic
warn1 <- character(0)
m1 <- withCallingHandlers(
  glmer(as.formula(paste("edited ~", fx, "+ log_age + (1 | repo)")), data = d, family = binomial,
        control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))),
  warning = function(w) { warn1 <<- c(warn1, conditionMessage(w)); invokeRestart("muffleWarning") })
conv1 <- length(m1@optinfo$conv$lme4$messages) == 0 && length(warn1) == 0
r1 <- wald(fixef(m1), sqrt(diag(as.matrix(vcov(m1)))), "model1_logistic", "lme4::glmer binomial (1|repo)",
           conv1, paste(c(warn1, m1@optinfo$conv$lme4$messages), collapse = " | "))
write.csv(as.matrix(vcov(m1)), paste0(stem, "_model1_vcov.csv"))

# Model 2: negative binomial on commit_count - 1 among edited skills
e <- d[d$edited == 1, ]
f2 <- as.formula(paste("extra_commits ~", fx, "+ offset(log_age)"))
warn2 <- character(0)
m2 <- tryCatch(withCallingHandlers(
  glmmTMB(update(f2, . ~ . + (1 | repo)), data = e, family = nbinom2),
  warning = function(w) { warn2 <<- c(warn2, conditionMessage(w)); invokeRestart("muffleWarning") }),
  error = function(err) { warn2 <<- c(warn2, conditionMessage(err)); NULL })
ok2 <- !is.null(m2) && m2$fit$convergence == 0 && isTRUE(m2$sdr$pdHess)
if (ok2) {
  b <- fixef(m2)$cond
  r2 <- wald(b, sqrt(diag(vcov(m2)$cond)), "model2_negbin", "glmmTMB nbinom2 (1|repo)", TRUE,
             paste(warn2, collapse = " | "))
} else {
  g <- withCallingHandlers(glm.nb(f2, data = e),
                           warning = function(w) { warn2 <<- c(warn2, conditionMessage(w)); invokeRestart("muffleWarning") })
  V <- vcovCL(g, cluster = ~repo)
  r2 <- wald(coef(g), sqrt(diag(V)), "model2_negbin",
             "MASS::glm.nb, cluster-robust SE by repo (random intercept did not converge)", g$converged,
             paste(unique(warn2), collapse = " | "))
}
# Check: population-average NB with repo-clustered SEs, reported alongside Model 2.
warn3 <- character(0)
g <- withCallingHandlers(glm.nb(f2, data = e),
                         warning = function(w) { warn3 <<- c(warn3, conditionMessage(w)); invokeRestart("muffleWarning") })
r3 <- wald(coef(g), sqrt(diag(vcovCL(g, cluster = ~repo))), "model2_negbin_check",
           "MASS::glm.nb, cluster-robust SE by repo (check)", g$converged && length(warn3) == 0,
           paste(unique(warn3), collapse = " | "))
out <- rbind(r1, r2, r3)
out$n <- c(rep(nrow(d), nrow(r1)), rep(nrow(e), nrow(r2) + nrow(r3)))
out$n_repos <- c(rep(nlevels(droplevels(d$repo)), nrow(r1)), rep(nlevels(droplevels(e$repo)), nrow(r2) + nrow(r3)))
write.csv(out, paste0(stem, "_coefs.csv"), row.names = FALSE)
"""


def rq2(d, name):
    v = d[d["age_days"] >= 60].dropna(subset=["body_ce", "desc_ce"]).copy()
    v = v[v["prose_tokens"] > 0]
    # z-scores are computed on the Model 1 data and reused in Model 2 so both share units.
    stats = {c: (v[c].mean(), v[c].std()) for c in ["body_ce", "desc_ce"]}
    rq2_data = pd.DataFrame({
        "repo": v["repo_full_name"],
        "edited": (v["commit_count"] > 1).astype(int),
        "extra_commits": v["commit_count"] - 1,
        "z_body_ce": (v["body_ce"] - stats["body_ce"][0]) / stats["body_ce"][1],
        "z_desc_ce": (v["desc_ce"] - stats["desc_ce"][0]) / stats["desc_ce"][1],
        "agent": v["agent"],
        "log_tokens": np.log(v["prose_tokens"]),
        "log_age": np.log(v["age_days"]),
        "log_stars": np.log(v["stars"]),
        "has_scripts": v["has_scripts"].fillna(0).astype(int),
    })
    stem = OUT / f"stats_rq2_{name}"
    rq2_data.to_csv(f"{stem}_data.csv", index=False)
    script = OUT / "rq2_models.R"
    script.write_text(R_SCRIPT, encoding="utf-8")
    subprocess.run(["Rscript", str(script), f"{stem}_data.csv", str(stem)], check=True)
    coefs = pd.read_csv(f"{stem}_coefs.csv")
    coefs["ratio"] = np.exp(coefs["estimate"])
    coefs["ratio_ci_low"] = np.exp(coefs["estimate"] - 1.96 * coefs["se"])
    coefs["ratio_ci_high"] = np.exp(coefs["estimate"] + 1.96 * coefs["se"])
    vcov = pd.read_csv(f"{stem}_model1_vcov.csv", index_col=0)
    return coefs, rq2_data, stats, vcov


# ------------------------------------------------------------------ figures ----
def fig_violin(commits_by_field, path):
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.2))
    for ax, (field, commits) in zip(axes, commits_by_field.items()):
        data = [commits.loc[commits["agent"] == 1, "ce"], commits.loc[commits["agent"] == 0, "ce"]]
        parts = ax.violinplot(data, showmedians=True, showextrema=False)
        for body, color in zip(parts["bodies"], ["#d1495b", "#00798c"]):
            body.set_facecolor(color)
            body.set_alpha(0.6)
        ax.set_xticks([1, 2], [f"agent (n={len(data[0]):,})", f"human (n={len(data[1]):,})"])
        ax.set_ylabel(f"cross-entropy, bits/token (order {ORDER})")
        ax.set_title(f"{FIELDS[field]}, one value per first commit")
    fig.suptitle("Primary sample: canonical, copy_count == 1")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_pred_edit(coefs, data, stats, vcov, path):
    m1 = coefs[coefs["model"] == "model1_logistic"].set_index("term")
    terms = list(m1.index)
    beta = m1["estimate"].to_numpy()
    V = vcov.loc[terms, terms].to_numpy()
    zgrid = np.linspace(data["z_body_ce"].quantile(0.01), data["z_body_ce"].quantile(0.99), 200)
    means = data.mean(numeric_only=True)
    X = np.column_stack([np.ones_like(zgrid) if t == "(Intercept)" else
                         zgrid if t == "z_body_ce" else np.full_like(zgrid, means[t]) for t in terms])
    eta = X @ beta
    se = np.sqrt(np.einsum("ij,jk,ik->i", X, V, X))
    expit = lambda a: 1 / (1 + np.exp(-a))
    ce = zgrid * stats["body_ce"][1] + stats["body_ce"][0]
    fig, ax = plt.subplots(figsize=(6, 4.2))
    ax.fill_between(ce, expit(eta - 1.96 * se), expit(eta + 1.96 * se), color="#00798c", alpha=0.25, lw=0)
    ax.plot(ce, expit(eta), color="#00798c")
    ax.set_xlabel(f"body prose cross-entropy, bits/token (1st-99th percentile)")
    ax.set_ylabel("predicted P(edited)")
    ax.set_title("Model 1, primary sample (other predictors at means, repo effect = 0)", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


# ------------------------------------------------------------------ main ----
def main():
    np.random.seed(SEED)
    samples = load_samples()
    emit("# Results: naturalness of agent-authored vs developer-written skills\n")
    emit(f"Cross-entropy from naturalness.py (KenLM order {ORDER}, 10-fold grouped CV, bits/token). "
         f"Seed {SEED}. Holm correction within each sample over the {len(RQ2_TERMS) * 2 + 6} tests in the Holm "
         "table (RQ1: Mann-Whitney, TOST and mixed model for prose and description; RQ2: body and description "
         "cross-entropy in Model 1 and Model 2).\n")
    emit("## Samples\n")
    sizes = sample_sizes(samples)
    sizes.to_csv(OUT / "stats_sample_sizes.csv", index=False)
    emit(md(sizes) + "\n")

    all_tests, all_rq2 = [], []
    for name in SAMPLE_ORDER:
        d = samples[name]
        tests, commits_by_field = [], {}
        for field in FIELDS:
            t, commits = rq1_tests(d, field)
            commits_by_field[field] = commits
            tests += t + [rq1_mixed(d, field, name)]
        coefs, rq2_data, zstats, vcov = rq2(d, name)
        coefs["sample"] = name
        all_rq2.append(coefs)
        primary_models = coefs["model"].isin(["model1_logistic", "model2_negbin"])
        for _, row in coefs[primary_models & coefs["term"].isin(RQ2_TERMS)].iterrows():
            tests.append({"test": f"RQ2 {row['model']} {row['term']}", "estimate": row["ratio"],
                          "ci_low": row["ratio_ci_low"], "ci_high": row["ratio_ci_high"], "p": row["p"],
                          "stat": row["z"], "unit": "OR" if row["model"] == "model1_logistic" else "RR",
                          "converged": row["converged"], "notes": row["method"]})
        t = pd.DataFrame(tests)
        t["p_holm"] = multipletests(t["p"], method="holm")[1]
        t["sample"] = name
        all_tests.append(t)
        if name == "primary":
            fig_violin(commits_by_field, OUT / "fig_violin_ce.png")
            fig_pred_edit(coefs, rq2_data, zstats, vcov, OUT / "fig_pred_edit.png")

    tests = pd.concat(all_tests, ignore_index=True)
    tests.to_csv(OUT / "stats_tests.csv", index=False)
    rq2_all = pd.concat(all_rq2, ignore_index=True)
    rq2_all.to_csv(OUT / "stats_rq2_coefs.csv", index=False)

    for name in SAMPLE_ORDER:
        t = tests[tests["sample"] == name]
        emit(f"## {SAMPLE_LABEL[name]}\n")
        emit("### RQ1: agent vs human cross-entropy\n")
        r1 = t[t["test"].str.startswith("RQ1")]
        cols = ["test", "unit", "n_agent", "n_human", "median_agent", "median_human", "estimate", "ci_low",
                "ci_high", "p", "p_holm"]
        emit("Mann-Whitney and TOST use one value per first commit; the mixed model uses skills. "
             "Medians are of per-commit medians, in bits/token.\n")
        emit(md(r1[cols], floatfmt=".4g") + "\n")
        mixed = r1[r1["test"].str.contains("mixed")]
        emit("Mixed models (lme4::lmer, REML, Wald z): " + "; ".join(
            f"{r.test}: converged={r.converged}, {r.notes}" for r in mixed.itertuples()) + "\n")
        emit("### RQ2: naturalness and editing (age_days >= 60)\n")
        c = rq2_all[rq2_all["sample"] == name]
        for model, label in [("model1_logistic", "Model 1: P(edited), odds ratios"),
                             ("model2_negbin", "Model 2: extra commits among edited skills, rate ratios"),
                             ("model2_negbin_check", "Model 2 check (not in Holm family): population-average "
                                                     "NB, rate ratios")]:
            m = c[c["model"] == model]
            emit(f"**{label}** (n = {int(m['n'].iloc[0]):,} skills, {int(m['n_repos'].iloc[0]):,} repos; "
                 f"{m['method'].iloc[0]}; converged = {m['converged'].iloc[0]})\n")
            emit(md(m[["term", "estimate", "se", "ratio", "ratio_ci_low", "ratio_ci_high", "p"]], floatfmt=".4g") + "\n")
            note = str(m["note"].iloc[0]) if pd.notna(m["note"].iloc[0]) else ""
            if note:
                emit(f"Fit messages: {note}\n")
        emit("### Holm-adjusted tests\n")
        emit(md(t[["test", "unit", "estimate", "ci_low", "ci_high", "p", "p_holm"]], floatfmt=".4g") + "\n")

    emit("## Sensitivity: sign and significance across samples\n")
    emit(f"Significant = Holm-adjusted p < {ALPHA}. Sign: r or coefficient > 0, or ratio > 1 → '+'. "
         "For TOST, significant means equivalence within |r| < 0.1 and the sign column is not used. "
         "`holds` = same sign and same significance as the primary sample.\n")
    rows = []
    for test in tests.loc[tests["sample"] == "primary", "test"]:
        row = {"test": test}
        ref = None
        for name in SAMPLE_ORDER:
            t = tests[(tests["sample"] == name) & (tests["test"] == test)].iloc[0]
            ratio = t["unit"] in ("OR", "RR")
            sign = "+" if (t["estimate"] > 1 if ratio else t["estimate"] > 0) else "-"
            sig = t["p_holm"] < ALPHA
            cell = (sign if "TOST" not in test else "") + (" sig" if sig else " ns")
            row[name] = f"{cell.strip()} ({t['estimate']:.3g}, p_holm={t['p_holm']:.2g})"
            if name == "primary":
                ref = (sign, sig)
            else:
                same = sig == ref[1] and ("TOST" in test or sign == ref[0])
                row[f"{name} holds"] = "yes" if same else "no"
        rows.append(row)
    sens = pd.DataFrame(rows)
    sens.to_csv(OUT / "stats_sensitivity.csv", index=False)
    emit(md(sens) + "\n")

    nat_orders = OUT / "naturalness_summary.md"
    if nat_orders.exists():
        emit("## Naturalness outputs (from naturalness.py)\n")
        emit(nat_orders.read_text(encoding="utf-8").split("\n", 1)[1])
    emit("## Figures\n")
    emit("- `out/fig_violin_ce.png`: agent vs human cross-entropy (primary sample, per first commit)")
    emit("- `out/fig_pred_edit.png`: Model 1 predicted probability of editing across body prose cross-entropy\n")
    baseline = OUT / "baseline_readme_summary.md"  # written by baseline_readmes.py
    if baseline.exists():
        emit(baseline.read_text(encoding="utf-8").rstrip() + "\n")
    (HERE / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
