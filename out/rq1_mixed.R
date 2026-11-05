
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
