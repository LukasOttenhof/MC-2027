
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
