
suppressPackageStartupMessages(library(lme4))
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1]); d$repo <- factor(d$repo)
out <- NULL
for (key in unique(d$series)) {
  x <- d[d$series == key, ]
  x$c_month <- x$month_index - mean(x$month_index); x$c_log_tokens <- x$log_tokens - mean(x$log_tokens)
  w <- character(0)
  h <- function(e) { w <<- c(w, conditionMessage(e)); invokeRestart("muffleWarning") }
  if (grepl("^cloning", key)) {
    m <- withCallingHandlers(glmer(value ~ c_month + c_log_tokens + agent + (1 | repo), data = x, family = binomial,
                                   control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))),
                             warning = h)
    method <- "lme4::glmer binomial (1|repo); slope on log-odds scale"
  } else {
    m <- withCallingHandlers(lmer(value ~ c_month + c_log_tokens + agent + (1 | repo), data = x, REML = TRUE),
                             warning = h)
    method <- "lme4::lmer (1|repo), REML"
  }
  msgs <- unique(c(w, m@optinfo$conv$lme4$messages))
  b <- fixef(m); se <- sqrt(diag(as.matrix(vcov(m))))
  out <- rbind(out, data.frame(series = key, term = names(b), estimate = b, se = se, z = b / se,
                               p = 2 * pnorm(-abs(b / se)), method = method, n = nrow(x),
                               n_repos = nlevels(droplevels(x$repo)), converged = length(msgs) == 0,
                               singular = isSingular(m), note = paste(msgs, collapse = " | "), row.names = NULL))
}
write.csv(out, args[2], row.names = FALSE)
