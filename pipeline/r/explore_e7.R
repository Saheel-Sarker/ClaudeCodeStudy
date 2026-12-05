# EXPLORATION E7: explore.R's E1, E4a and E4c on the E6 adopters only (ongoing coding projects).
# EXPLORATION, ADDED AFTER SEEING RESULTS (dated note 21, prereg/addenda/2026-12-04_exploration_plan.md).
# Runs E1 (dose), E2 (one score per adopter), E4a (model actually used), E4b (tighter windows), E4c (per-size outcomes
# for RQ2 size groups and RQ3 windows). E3 (case reading) uses E2's ranking and is done by hand.
# Setup as pipeline/r/posthoc_per_size.R: main RQ1 sample, same estimator and covariates; group runs unweighted.
# Usage: Rscript pipeline/r/explore.R -> results/exploration/ (explore.md, groups.csv, scores.csv)
suppressPackageStartupMessages({ library(didimputation); library(data.table); library(fixest) })
out_dir <- "results/exploration/e7"; dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)
raw <- fread("data/interim/panel_monthly.csv", colClasses = list(character = c("repo_name", "time", "event", "role", "window", "sample", "language")))
mt  <- fread("data/interim/matches.csv", colClasses = list(character = c("adopter", "control_1", "control_2", "control_3", "language")))
ex  <- fread("data/interim/explore_adopters.csv", colClasses = list(character = c("repo", "top_model", "model_era")))
sz  <- fread("data/interim/rq2_sizes.csv")
ctrl_long <- melt(mt[, .(adopter, control_1, control_2, control_3)], id.vars = "adopter", value.name = "control")[!is.na(control) & control != "", .(adopter, control)]
complete <- raw[, .(ok = all(!is.na(ncloc) & !is.na(cognitive_complexity))), by = repo_name][ok == TRUE, repo_name]
ads_all <- unique(raw[role == "adopter" & window %in% c("W1", "W2", "W3"), repo_name])
ok_ctrl <- ctrl_long[control %in% complete]
ads_ok <- intersect(intersect(ads_all, complete), unique(ok_ctrl$adopter))
mi <- function(s) as.numeric(substr(s, 1, 4)) * 12 + as.numeric(substr(s, 6, 7))
NONCODE <- c("HTML", "CSS", "SCSS", "Markdown", "MDX", "TeX", "Dockerfile", "Makefile", "Jupyter Notebook")
pre <- raw[repo_name %in% ads_ok][, h := mi(time) - mi(event)][h >= -6 & h <= -1]
info <- pre[, .(lang = language[1], ncloc_m1 = ncloc[h == -1][1], active = sum(commits > 0, na.rm = TRUE)), by = repo_name]
ads_ok <- intersect(ads_ok, info[!(lang %in% NONCODE) & !is.na(ncloc_m1) & ncloc_m1 >= 1000 & active >= 3, repo_name])
ctrl_ok <- unique(ok_ctrl[adopter %in% ads_ok, control])
d <- raw[repo_name %in% c(ads_ok, ctrl_ok)]
md <- c("# E7: E1, E4a, E4c on ongoing coding projects only (ADDED AFTER SEEING RESULTS; dated note 21)", "",
        sprintf("Sample: %d adopters, %d lookalikes (main RQ1 sample). Group runs unweighted.", length(ads_ok), length(ctrl_ok)))

mc <- function(s) as.numeric(substr(s, 1, 4)) * 12 + as.numeric(substr(s, 6, 7))
d[, ncloc_raw := ncloc]
d[, repo_id := as.numeric(factor(repo_name))]
d[, time_n := mc(time)][, event_n := ifelse(event == "" | is.na(event), 0, mc(event))]
d[, w := code_smells + vulnerabilities + bugs]
d[, warnings_per_kloc := ifelse(ncloc > 0, 1000 * w / ncloc, NA_real_)]
d[, complexity_per_kloc := ifelse(ncloc > 0, 1000 * cognitive_complexity / ncloc, NA_real_)]
for (v in c("lines_added", "warnings_per_kloc", "complexity_per_kloc", "age", "contributors", "stars", "issues")) d[[v]] <- log(d[[v]] + 1)
d[, `:=`(repo_name_str = repo_name, repo_name = repo_id, time = time_n, event = as.integer(event_n))]

Y <- c(lines_added = "Lines added", warnings_per_kloc = "Warnings per 1,000 lines", complexity_per_kloc = "Complexity per 1,000 lines")
FS <- ~ age + ncloc + contributors + stars + issues | repo_name + time
Z <- 1.96; pct <- function(b) 100 * (exp(b) - 1)
sub_of <- function(ads) d[repo_name_str %in% c(ads, ok_ctrl[adopter %in% ads, control])]
est_group <- function(ads, label, part) {
  dd <- sub_of(ads)
  rbindlist(lapply(names(Y), function(y) {
    r <- tryCatch(did_imputation(data = dd[!is.na(get(y))], yname = y, gname = "event", tname = "time", idname = "repo_name", first_stage = FS),
                  error = function(e) NULL)
    if (is.null(r)) return(data.table(part = part, group = label, n_treated = length(ads), outcome = y, estimate = NA_real_, std.error = NA_real_))
    r <- r[r$term == "treat", ]
    data.table(part = part, group = label, n_treated = length(ads), outcome = y, estimate = r$estimate, std.error = r$std.error)
  }))
}
all_groups <- list()
run_part <- function(part, title, groups) {
  res <- rbindlist(lapply(names(groups), function(g) est_group(groups[[g]], g, part)))
  res[, `:=`(pct = pct(estimate), pct_lo = pct(estimate - Z * std.error), pct_hi = pct(estimate + Z * std.error))]
  all_groups[[part]] <<- res
  f <- function(r) if (is.na(r$estimate)) "not estimated" else sprintf("%+.1f%% [%+.1f, %+.1f]", r$pct, r$pct_lo, r$pct_hi)
  md <<- c(md, "", paste0("## ", title), "", "| Group | Adopters | Lines added | Warnings per 1,000 lines | Complexity per 1,000 lines |", "|---|---|---|---|---|")
  for (g in names(groups)) { r <- res[group == g]
    md <<- c(md, sprintf("| %s | %d | %s | %s | %s |", g, length(groups[[g]]), f(r[outcome == "lines_added"]), f(r[outcome == "warnings_per_kloc"]), f(r[outcome == "complexity_per_kloc"]))) }
  invisible(res)
}
ex <- ex[repo %in% ads_ok]
md <- c(md, sprintf("Adopters with a commit list: %d of %d.", nrow(ex), length(ads_ok)))

# E1: dose
pos <- ex[claude_share > 0, claude_share]; cut <- median(pos)
ex[, dose := ifelse(claude_share == 0, "none (0%)", ifelse(claude_share <= cut, "light", "heavy"))]
run_part("E1", sprintf("E1. How much Claude wrote (share of commits in months 0-3 with a Claude trailer; light/heavy split at %.0f%%)", 100 * cut),
         list(`none (0%)` = ex[dose == "none (0%)", repo], light = ex[dose == "light", repo], heavy = ex[dose == "heavy", repo]))

# E4a: model actually used
run_part("E4a", "E4a. Model named most often in the adopter's trailers (adopters with no named model left out)",
         list(`4.5 or earlier` = ex[model_era == "4.5 or earlier", repo], `4.6 or later` = ex[model_era == "4.6 or later", repo]))

ai <- unique(d[event > 0 & repo_name_str %in% ads_ok, .(repo = repo_name_str, window, ev = event)])
# E4c: per-size outcomes for RQ2 groups and RQ3 windows
s2 <- sz[repo %in% ads_ok & !is.na(lines)]
c1 <- as.numeric(quantile(s2$lines, 1 / 3, type = 1)); c2 <- as.numeric(quantile(s2$lines, 2 / 3, type = 1))
s2[, third := ifelse(lines <= c1, "small", ifelse(lines <= c2, "medium", "large"))]
run_part("E4c_RQ2", sprintf("E4c. RQ2 size groups, per-size outcomes (thirds recomputed within these adopters, same method as the main run: cuts %g and %g lines; main run 78 and 143)", c1, c2),
         list(small = s2[third == "small", repo], medium = s2[third == "medium", repo], large = s2[third == "large", repo]))
run_part("E4c_RQ3", "E4c. RQ3 windows, per-size outcomes",
         setNames(lapply(c("W1", "W2", "W3"), function(x) ai[window == x, repo]), c("W1", "W2", "W3")))
fwrite(rbindlist(all_groups), file.path(out_dir, "groups.csv"))

writeLines(md, file.path(out_dir, "explore.md")); cat(md, sep = "
")
