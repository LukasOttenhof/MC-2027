
suppressPackageStartupMessages({library(lme4); library(glmmTMB); library(MASS); library(sandwich)})
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1]); stem <- args[2]
d$repo <- factor(d$repo)
fx1 <- "z_body_ce + z_desc_ce + agent + c_log_tokens + c_log_stars + has_scripts"
fx0 <- "agent + c_log_tokens + c_log_stars + has_scripts"
catch <- function(expr, env) withCallingHandlers(expr,
  warning = function(w) { env$w <- c(env$w, conditionMessage(w)); invokeRestart("muffleWarning") })
wald <- function(est, se, model, method, converged, note, n, n_repos) {
  z <- est / se
  data.frame(model = model, term = names(est), estimate = est, se = se, z = z, p = 2 * pnorm(-abs(z)),
             method = method, converged = converged, note = note, n = n, n_repos = n_repos, row.names = NULL)
}

# Model A: any spread (all rows). Continuous predictors centred on these rows (done in Python).
fitA <- function(fx) {
  env <- new.env(); env$w <- character(0)
  m <- catch(glmer(as.formula(paste("any ~", fx, "+ c_log_age + (1 | repo)")), data = d, family = binomial,
                   control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))), env)
  msgs <- c(env$w, m@optinfo$conv$lme4$messages)
  list(m = m, ok = length(msgs) == 0, note = paste(unique(msgs), collapse = " | "))
}
a1 <- fitA(fx1); a0 <- fitA(fx0)
rA <- wald(fixef(a1$m), sqrt(diag(as.matrix(vcov(a1$m)))), "A_any_spread", "lme4::glmer binomial (1|repo), ML Laplace",
           a1$ok, a1$note, nrow(d), nlevels(droplevels(d$repo)))
lA <- anova(a0$m, a1$m)
lrt <- data.frame(model = "A_any_spread", chisq = lA$Chisq[2], df = lA$Df[2], p = lA[["Pr(>Chisq)"]][2],
                  loglik_without = as.numeric(logLik(a0$m)), loglik_with = as.numeric(logLik(a1$m)),
                  converged_both = a0$ok && a1$ok, note = paste(c(a0$note, a1$note)[nzchar(c(a0$note, a1$note))], collapse = " | "),
                  n = nrow(d))

# Model B: spread > 0 rows, nbinom2 with offset(log_age). Predictors re-centred on these rows (Python).
e <- read.csv(args[3]); e$repo <- factor(e$repo)
fitB <- function(fx) {
  env <- new.env(); env$w <- character(0)
  m <- tryCatch(catch(glmmTMB(as.formula(paste("spread ~", fx, "+ offset(log_age) + (1 | repo)")), data = e,
                              family = truncated_nbinom2, REML = FALSE), env),
                error = function(err) { env$w <- c(env$w, conditionMessage(err)); NULL })
  ok <- !is.null(m) && m$fit$convergence == 0 && isTRUE(m$sdr$pdHess)
  list(m = m, ok = ok, note = paste(unique(env$w), collapse = " | "))
}
b1 <- fitB(fx1); b0 <- fitB(fx0)
if (!is.null(b1$m)) {
  rB <- wald(fixef(b1$m)$cond, sqrt(diag(vcov(b1$m)$cond)), "B_spread_count", "glmmTMB truncated_nbinom2 (1|repo), ML",
             b1$ok, b1$note, nrow(e), nlevels(droplevels(e$repo)))
} else {
  rB <- data.frame(model = "B_spread_count", term = NA, estimate = NA, se = NA, z = NA, p = NA,
                   method = "glmmTMB truncated_nbinom2 (1|repo), ML", converged = FALSE, note = b1$note, n = nrow(e),
                   n_repos = nlevels(droplevels(e$repo)))
}
if (!is.null(b1$m) && !is.null(b0$m)) {
  lB <- anova(b0$m, b1$m)
  lrt <- rbind(lrt, data.frame(model = "B_spread_count", chisq = lB$Chisq[2], df = lB[["Chi Df"]][2],
                               p = lB[["Pr(>Chisq)"]][2], loglik_without = as.numeric(logLik(b0$m)),
                               loglik_with = as.numeric(logLik(b1$m)), converged_both = b0$ok && b1$ok,
                               note = paste(c(b0$note, b1$note)[nzchar(c(b0$note, b1$note))], collapse = " | "),
                               n = nrow(e)))
}

# Check: glm.nb without random intercept, cluster-robust SEs by repo.
env <- new.env(); env$w <- character(0)
g <- catch(glm.nb(as.formula(paste("spread ~", fx1, "+ offset(log_age)")), data = e), env)
rC <- wald(coef(g), sqrt(diag(vcovCL(g, cluster = ~repo))), "B_check_glmnb", "MASS::glm.nb, cluster-robust SE by repo",
           g$converged && length(env$w) == 0, paste(unique(env$w), collapse = " | "), nrow(e), nlevels(droplevels(e$repo)))
write.csv(rbind(rA, rB, rC), paste0(stem, "_coefs.csv"), row.names = FALSE)
write.csv(lrt, paste0(stem, "_lrt.csv"), row.names = FALSE)
