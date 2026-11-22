# Dated note 12: Cursor monthly effects (horizons -6 to 6) for all five outcomes, re-estimated from the authors' data.
# Same data preparation and specification as check_native_cursor.R (R1.1 reproduction), run twice:
#   counter = true month counter (year*12 + month, dated note 5)  -> used in RQ1 Figure 1 (months 0 to 3)
#   yyyymm  = the authors' encoding                                -> to compare with the paper's Figure 3
# Output: results/cursor_months.csv (outcome, encoding, horizon, estimate, std.error, pct, pct_lo, pct_hi)
# Run: C:/scan-data/tools/R-4.3.3/bin/Rscript.exe pipeline/r/cursor_months.R
suppressPackageStartupMessages({ library(didimputation); library(data.table) })
src <- "C:/Users/sahee/OneDrive/Desktop/CursorStudy/CursorStudy/data"
out <- "C:/Users/sahee/OneDrive/Desktop/proposal/results/cursor_months.csv"
d0 <- fread(file.path(src, "panel_event_monthly.csv"))
d0$repo_name <- as.numeric(factor(d0$repo_name))
d0$event[is.na(d0$event)] <- ""
yyyymm <- function(s) as.numeric(gsub("-", "", s))
counter <- function(s) { y <- as.numeric(substr(s, 1, 4)); m <- as.numeric(substr(s, 6, 7)); y * 12 + m }
outs <- c("commits", "lines_added", "quality_warnings", "duplicated_lines_density", "cognitive_complexity")
build <- function(f) {
  d <- copy(d0)
  ev_y <- yyyymm(ifelse(d0$event == "", "0", d0$event))
  d$time <- f(d$time); d$event <- ifelse(d$event == "", 0, f(d$event))
  d <- d[ev_y < 202401 | (ev_y > 202407 & ev_y <= 202503)]   # the authors' adopter filter
  d$quality_warnings <- d$code_smells + d$vulnerabilities + d$bugs
  for (v in c(outs, "age", "contributors", "stars", "issues")) d[[v]] <- log(d[[v]] + 1)
  d
}
fs <- ~ age + ncloc + contributors + stars + issues | repo_name + time
res <- list()
for (enc in c("counter", "yyyymm")) {
  d <- build(if (enc == "counter") counter else yyyymm)
  cat(enc, ": rows", nrow(d), "\n")
  for (y in outs) {
    r <- did_imputation(data = d, yname = y, gname = "event", tname = "time", idname = "repo_name",
                        first_stage = fs, horizon = -6:6, pretrends = -6:-2)
    r <- as.data.table(r)[, .(term, estimate, std.error)]
    r[, `:=`(outcome = y, encoding = enc, horizon = suppressWarnings(as.integer(term)))]
    res[[paste(enc, y)]] <- r[!is.na(horizon)]
    cat("  done", y, "\n")
  }
}
res <- rbindlist(res)
res[, `:=`(pct = 100 * (exp(estimate) - 1),
           pct_lo = 100 * (exp(estimate - 1.96 * std.error) - 1),
           pct_hi = 100 * (exp(estimate + 1.96 * std.error) - 1))]
setcolorder(res, c("outcome", "encoding", "horizon", "estimate", "std.error", "pct", "pct_lo", "pct_hi"))
fwrite(res[order(outcome, encoding, horizon)], out)
print(dcast(res[horizon >= 0 & horizon <= 3], outcome + horizon ~ encoding, value.var = "pct"), digits = 3)
cat("wrote", nrow(res), "rows to", out, "\n")
