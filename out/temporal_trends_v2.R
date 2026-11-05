
suppressPackageStartupMessages(library(lme4))
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1]); d$repo <- factor(d$repo)
row <- function(m, key, method, attempt, msgs, x) {
  b <- fixef(m); se <- sqrt(diag(as.matrix(vcov(m))))
  data.frame(series = key, attempt = attempt, term = names(b), estimate = b, se = se, z = b / se,
             p = 2 * pnorm(-abs(b / se)), method = method, n = nrow(x), n_repos = nlevels(droplevels(x$repo)),
             converged = length(msgs) == 0, singular = isSingular(m), note = paste(msgs, collapse = " | "),
             row.names = NULL)
}
fit <- function(expr) {
  w <- character(0)
  m <- withCallingHandlers(expr, warning = function(e) { w <<- c(w, conditionMessage(e)); invokeRestart("muffleWarning") })
  list(m = m, msgs = unique(c(w, m@optinfo$conv$lme4$messages)))
}
out <- NULL
for (key in unique(d$series)) {
  x <- d[d$series == key, ]
  x$c_month <- x$month_index - mean(x$month_index)
  x$c_log_tokens <- x$log_tokens - mean(x$log_tokens)
  x$c_log_desc_tokens <- x$log_desc_tokens - mean(x$log_desc_tokens)
  if (key == "cloning") {
    f <- value ~ c_month + c_log_tokens + agent + (1 | repo)
    r <- fit(glmer(f, data = x, family = binomial))
    out <- rbind(out, row(r$m, key, "lme4::glmer binomial (1|repo), default optimizer; slope on log-odds scale",
                          "default", r$msgs, x))
    if (length(r$msgs) > 0) {
      r2 <- fit(glmer(f, data = x, family = binomial,
                      control = glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))))
      out <- rbind(out, row(r2$m, key, "lme4::glmer binomial (1|repo), bobyqa refit; slope on log-odds scale",
                            "bobyqa", r2$msgs, x))
    }
  } else {
    f <- if (key == "semantic") value ~ c_month + c_log_tokens + c_log_desc_tokens + agent + (1 | repo)
         else value ~ c_month + c_log_tokens + agent + (1 | repo)
    r <- fit(lmer(f, data = x, REML = TRUE))
    out <- rbind(out, row(r$m, key, "lme4::lmer (1|repo), REML", "default", r$msgs, x))
  }
}
write.csv(out, args[2], row.names = FALSE)
