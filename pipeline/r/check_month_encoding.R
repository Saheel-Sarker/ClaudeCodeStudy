# Check: does storing months as YYYYMM numbers (as the authors' notebook does) break "months since adoption" across a
# year boundary (202501 - 202412 = 89, not 1)? Compare the authors' encoding with a true month counter (year*12 + month)
# on the authors' Cursor data, for the overall (static) and monthly (dynamic) estimates.
suppressPackageStartupMessages({ library(didimputation); library(data.table) })
src <- "C:/Users/sahee/OneDrive/Desktop/CursorStudy/CursorStudy/data"
d0 <- fread(file.path(src, "panel_event_monthly.csv"))
d0$repo_name <- as.numeric(factor(d0$repo_name))
d0$event[is.na(d0$event)] <- ""
yyyymm <- function(s) as.numeric(gsub("-", "", s))
counter <- function(s) { y <- as.numeric(substr(s, 1, 4)); m <- as.numeric(substr(s, 6, 7)); y * 12 + m }
build <- function(f) {
  d <- copy(d0); d$time_s <- d$time
  d$time <- f(d$time_s); d$event <- ifelse(d$event == "", 0, f(d$event))
  ev_y <- yyyymm(ifelse(d0$event == "", "0", d0$event))
  keep <- ev_y < 202401 | (ev_y > 202407 & ev_y <= 202503); d <- d[keep]
  d$quality_warnings <- d$code_smells + d$vulnerabilities + d$bugs
  for (v in c("lines_added", "quality_warnings", "age", "contributors", "stars", "issues")) d[[v]] <- log(d[[v]] + 1)
  d }
a <- build(yyyymm); b <- build(counter)
rel_a <- with(a[event > 0], time - event); rel_b <- with(b[event > 0], time - event)
cat("Treated rows:", length(rel_a), "\n")
cat("YYYYMM encoding: rows with |months since adoption| > 24 (impossible values):", sum(abs(rel_a) > 24), "\n")
cat("Month counter:   rows with |months since adoption| > 24:", sum(abs(rel_b) > 24), "\n")
fs <- ~ age + ncloc + contributors + stars + issues | repo_name + time
for (y in c("quality_warnings", "lines_added")) {
  sa <- did_imputation(data = a, yname = y, gname = "event", tname = "time", idname = "repo_name", first_stage = fs)
  sb <- did_imputation(data = b, yname = y, gname = "event", tname = "time", idname = "repo_name", first_stage = fs)
  cat(sprintf("%s static: YYYYMM %.4f (%.4f) | counter %.4f (%.4f)\n", y, sa$estimate, sa$std.error, sb$estimate, sb$std.error))
  da <- did_imputation(data = a, yname = y, gname = "event", tname = "time", idname = "repo_name", first_stage = fs, horizon = -6:6, pretrends = -6:-2)
  db <- did_imputation(data = b, yname = y, gname = "event", tname = "time", idname = "repo_name", first_stage = fs, horizon = -6:6, pretrends = -6:-2)
  m <- merge(data.table(term = da$term, yyyymm = da$estimate), data.table(term = db$term, counter = db$estimate), by = "term", all = TRUE)
  m[, h := suppressWarnings(as.integer(term))]; m <- m[order(h)]
  cat(y, "dynamic (percent):\n"); print(m[!is.na(h), .(h, yyyymm = round(100 * (exp(yyyymm) - 1), 1), counter = round(100 * (exp(counter) - 1), 1))])
}
