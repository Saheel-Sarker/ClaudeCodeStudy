# EXPLORATION E5 (dated note 21, 'Changes after writing'; ADDED AFTER SEEING RESULTS). Copy of posthoc_per_size.R
# (C-022) with one change: adopters whose lines of code jump or fall by at least 1.5 times over months -1 to 3 are left
# out (lookalikes are not filtered). Output: results/exploration/e5_no_jumps.md and .csv
# ADDED AFTER SEEING RESULTS (2026-12-04; change-log C-022). Not part of any locked ruleset; reported whatever it shows.
# Question: is the code itself getting messier, or is there just more of it? RQ1's warnings and complexity are project
# totals, so they grow with project size. This re-runs the main RQ1 model (same sample, weights, estimator, covariates,
# copied from run_analysis.R) on three outcomes:
#   ncloc                 project size (lines of code), log(x+1)
#   warnings_per_kloc     (bugs + vulnerabilities + code smells) per 1,000 lines of code, log(x+1)
#   complexity_per_kloc   cognitive complexity per 1,000 lines of code, log(x+1)
# Months with ncloc = 0 have no per-size value and are left out (count logged). ncloc stays a covariate, as in the main
# model; for the per-size outcomes this adjusts for size twice, which is noted as a caution.
# Usage: Rscript pipeline/r/posthoc_per_size.R  -> results/analysis_posthoc/per_size.md and per_size.csv
suppressPackageStartupMessages({ library(didimputation); library(data.table) })
out_dir <- "results/exploration"; dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)
raw <- fread("data/interim/panel_monthly.csv", colClasses = list(character = c("repo_name", "time", "event", "role", "window", "sample", "language")))
mt  <- fread("data/interim/matches.csv", colClasses = list(character = c("adopter", "control_1", "control_2", "control_3", "language")))
ctrl_long <- melt(mt[, .(adopter, control_1, control_2, control_3)], id.vars = "adopter", value.name = "control")[!is.na(control) & control != "", .(adopter, control)]
complete <- raw[, .(ok = all(!is.na(ncloc) & !is.na(cognitive_complexity))), by = repo_name][ok == TRUE, repo_name]
ads_all <- unique(raw[role == "adopter" & window %in% c("W1", "W2", "W3"), repo_name])
ok_ctrl <- ctrl_long[control %in% complete]
ads_ok <- intersect(intersect(ads_all, complete), unique(ok_ctrl$adopter))
mi <- function(s) as.numeric(substr(s, 1, 4)) * 12 + as.numeric(substr(s, 6, 7))
jr <- raw[repo_name %in% ads_ok][, h := mi(time) - mi(event)][h >= -1 & h <= 3 & ncloc > 0, .(r = max(ncloc) / min(ncloc)), by = repo_name]
jumpers <- jr[r >= 1.5, repo_name]; n_before <- length(ads_ok)
ads_ok <- setdiff(ads_ok, jumpers)
ctrl_ok <- unique(ok_ctrl[adopter %in% ads_ok, control])
d <- raw[repo_name %in% c(ads_ok, ctrl_ok)]
md <- c("# E5: per-size check without adopters with a code-size jump (ADDED AFTER SEEING RESULTS; dated note 21)", "", sprintf("Adopters left out for a jump: %d of %d.", length(jumpers), n_before),
        sprintf("Same sample as the main RQ1 run: %d adopters, %d lookalikes, %d rows.", length(ads_ok), length(ctrl_ok), nrow(d)))
n0 <- d[ncloc == 0, .N]
md <- c(md, sprintf("Months with 0 lines of code (no per-size value, left out of the per-size outcomes only): %d.", n0))

mc <- function(s) as.numeric(substr(s, 1, 4)) * 12 + as.numeric(substr(s, 6, 7))
d[, repo_id := as.numeric(factor(repo_name))]
d[, time_n := mc(time)][, event_n := ifelse(event == "" | is.na(event), 0, mc(event))]
d[, w := code_smells + vulnerabilities + bugs]
d[, warnings_per_kloc := ifelse(ncloc > 0, 1000 * w / ncloc, NA_real_)]
d[, complexity_per_kloc := ifelse(ncloc > 0, 1000 * cognitive_complexity / ncloc, NA_real_)]
d[, size := ncloc]
for (v in c("size", "warnings_per_kloc", "complexity_per_kloc", "age", "contributors", "stars", "issues")) d[[v]] <- log(d[[v]] + 1)
# window weights, dated note 7 (same as run_analysis.R)
cnt <- readLines("results/count_pass_summary_1900pages.txt", warn = FALSE)
pop <- sapply(c("W1", "W2", "W3"), function(x) as.numeric(sub(".*estimated ([0-9]+).*", "\\1", grep(paste0("^\\s*", x, " \\("), cnt, value = TRUE)[1])))
win <- unique(d[repo_name %in% ads_ok, .(repo_name, window)])
sh <- win[, .N, by = window][, share := N / sum(N)][, wt := (pop[window] / sum(pop)) / share]
d[, wt := ifelse(event_n > 0, sh$wt[match(window, sh$window)], 1)]
d[, `:=`(repo_name_str = repo_name, repo_name = repo_id, time = time_n, event = as.integer(event_n))]
md <- c(md, sprintf("Window weights: %s.", paste(sprintf("%s %.2f", sh$window, sh$wt), collapse = ", ")), "")

FS <- ~ age + ncloc + contributors + stars + issues | repo_name + time
pct <- function(b) 100 * (exp(b) - 1); Z <- 1.96
run <- function(y, horizon = NULL) {
  dd <- d[!is.na(get(y))]
  r <- did_imputation(data = dd, yname = y, gname = "event", tname = "time", idname = "repo_name", first_stage = FS,
                      wname = "wt", horizon = horizon, pretrends = if (is.null(horizon)) NULL else -6:-2)
  data.table(outcome = y, term = r$term, estimate = r$estimate, std.error = r$std.error)
}
Y <- c(size = "Project size (lines of code)", warnings_per_kloc = "Warnings per 1,000 lines", complexity_per_kloc = "Complexity per 1,000 lines")
st <- rbindlist(lapply(names(Y), run)); dy <- rbindlist(lapply(names(Y), run, horizon = -6:4))
all <- rbind(st[, horizon := NA_integer_], dy[, horizon := suppressWarnings(as.integer(term))][!is.na(horizon)])
all[, `:=`(pct = pct(estimate), pct_lo = pct(estimate - Z * std.error), pct_hi = pct(estimate + Z * std.error))]
fwrite(all, file.path(out_dir, "e5_no_jumps.csv"))
f <- function(r) sprintf("%+.1f%% [%+.1f, %+.1f]", r$pct, r$pct_lo, r$pct_hi)
md <- c(md, "| Outcome | Overall effect [95% range] | Month 0 | Month 1 | Month 2 | Month 3 | Months -6 to -2 excluding zero |", "|---|---|---|---|---|---|---|")
for (y in names(Y)) {
  s <- all[outcome == y & is.na(horizon)]; m <- function(h) f(all[outcome == y & horizon == h])
  pre <- all[outcome == y & horizon <= -2]; npre <- sum(pre$pct_lo > 0 | pre$pct_hi < 0)
  md <- c(md, sprintf("| %s | %s | %s | %s | %s | %s | %d of %d |", Y[y], f(s), m(0), m(1), m(2), m(3), npre, nrow(pre)))
}
writeLines(md, file.path(out_dir, "e5_no_jumps.md")); cat(md, sep = "\n")
