
suppressPackageStartupMessages({library(lme4); library(glmmTMB); library(MASS); library(sandwich)})
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1]); e <- read.csv(args[2]); stem <- args[3]
fx1 <- args[4]; fx0 <- args[5]; do_lrt <- args[6] == "1"
d$repo <- factor(d$repo); e$repo <- factor(e$repo)
catch <- function(expr, env) withCallingHandlers(expr,
  warning = function(w) { env$w <- c(env$w, conditionMessage(w)); invokeRestart("muffleWarning") })
wald <- function(est, se, model, method, converged, note, n, n_repos, singular = NA) {
  z <- est / se
  data.frame(model = model, term = names(est), estimate = est, se = se, z = z, p = 2 * pnorm(-abs(z)),
             method = method, converged = converged, singular = singular, note = note, n = n, n_repos = n_repos,
             row.names = NULL)
}
fitA <- function(fx) {
  env <- new.env(); env$w <- character(0)
  m <- catch(glmer(as.formula(paste("any ~", fx, "+ c_log_age + (1 | repo)")), data = d, family = binomial,
                   control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))), env)
  msgs <- unique(c(env$w, m@optinfo$conv$lme4$messages))
  list(m = m, ok = length(msgs) == 0, note = paste(msgs, collapse = " | "))
}
fitB <- function(fx) {
  env <- new.env(); env$w <- character(0)
  m <- tryCatch(catch(glmmTMB(as.formula(paste("count ~", fx, "+ offset(log_age) + (1 | repo)")), data = e,
                              family = truncated_nbinom2, REML = FALSE), env),
                error = function(err) { env$w <- c(env$w, conditionMessage(err)); NULL })
  ok <- !is.null(m) && m$fit$convergence == 0 && isTRUE(m$sdr$pdHess)
  list(m = m, ok = ok, note = paste(unique(env$w), collapse = " | "))
}
a1 <- fitA(fx1)
rA <- wald(fixef(a1$m), sqrt(diag(as.matrix(vcov(a1$m)))), "A", "lme4::glmer binomial (1|repo), ML Laplace",
           a1$ok, a1$note, nrow(d), nlevels(droplevels(d$repo)), isSingular(a1$m))
b1 <- fitB(fx1)
if (!is.null(b1$m)) {
  rB <- wald(fixef(b1$m)$cond, sqrt(diag(vcov(b1$m)$cond)), "B", "glmmTMB truncated_nbinom2 (1|repo), ML",
             b1$ok, b1$note, nrow(e), nlevels(droplevels(e$repo)))
} else {
  rB <- data.frame(model = "B", term = NA, estimate = NA, se = NA, z = NA, p = NA, method = "glmmTMB truncated_nbinom2",
                   converged = FALSE, singular = NA, note = b1$note, n = nrow(e), n_repos = nlevels(droplevels(e$repo)))
}
env <- new.env(); env$w <- character(0)
g <- catch(glm.nb(as.formula(paste("count ~", fx1, "+ offset(log_age)")), data = e), env)
rC <- wald(coef(g), sqrt(diag(vcovCL(g, cluster = ~repo))), "B_check", "MASS::glm.nb, cluster-robust SE by repo",
           g$converged && length(env$w) == 0, paste(unique(env$w), collapse = " | "), nrow(e), nlevels(droplevels(e$repo)))
write.csv(rbind(rA, rB, rC), paste0(stem, "_coefs.csv"), row.names = FALSE)
if (do_lrt) {
  a0 <- fitA(fx0); lA <- anova(a0$m, a1$m)
  lrt <- data.frame(model = "A", chisq = lA$Chisq[2], df = lA$Df[2], p = lA[["Pr(>Chisq)"]][2],
                    converged_both = a0$ok && a1$ok, n = nrow(d))
  b0 <- fitB(fx0)
  if (!is.null(b0$m) && !is.null(b1$m)) {
    lB <- anova(b0$m, b1$m)
    lrt <- rbind(lrt, data.frame(model = "B", chisq = lB$Chisq[2], df = lB[["Chi Df"]][2], p = lB[["Pr(>Chisq)"]][2],
                                 converged_both = b0$ok && b1$ok, n = nrow(e)))
  }
  write.csv(lrt, paste0(stem, "_lrt.csv"), row.names = FALSE)
}
