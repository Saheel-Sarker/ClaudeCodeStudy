# EXPLORATION, ADDED AFTER SEEING RESULTS (dated note 21, prereg/addenda/2026-12-04_exploration_plan.md).
# Runs E1 (dose), E2 (one score per adopter), E4a (model actually used), E4b (tighter windows), E4c (per-size outcomes
# for RQ2 size groups and RQ3 windows). E3 (case reading) uses E2's ranking and is done by hand.
# Setup as pipeline/r/posthoc_per_size.R: main RQ1 sample, same estimator and covariates; group runs unweighted.
# Usage: Rscript pipeline/r/explore.R -> results/exploration/ (explore.md, groups.csv, scores.csv)
suppressPackageStartupMessages({ library(didimputation); library(data.table); library(fixest) })
out_dir <- "results/exploration"; dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)
raw <- fread("data/interim/panel_monthly.csv", colClasses = list(character = c("repo_name", "time", "event", "role", "window", "sample", "language")))
mt  <- fread("data/interim/matches.csv", colClasses = list(character = c("adopter", "control_1", "control_2", "control_3", "language")))
ex  <- fread("data/interim/explore_adopters.csv", colClasses = list(character = c("repo", "top_model", "model_era")))
sz  <- fread("data/interim/rq2_sizes.csv")
ctrl_long <- melt(mt[, .(adopter, control_1, control_2, control_3)], id.vars = "adopter", value.name = "control")[!is.na(control) & control != "", .(adopter, control)]
complete <- raw[, .(ok = all(!is.na(ncloc) & !is.na(cognitive_complexity))), by = repo_name][ok == TRUE, repo_name]
ads_all <- unique(raw[role == "adopter" & window %in% c("W1", "W2", "W3"), repo_name])
ok_ctrl <- ctrl_long[control %in% complete]
ads_ok <- intersect(intersect(ads_all, complete), unique(ok_ctrl$adopter))
ctrl_ok <- unique(ok_ctrl[adopter %in% ads_ok, control])
d <- raw[repo_name %in% c(ads_ok, ctrl_ok)]
md <- c("# Exploration results (ADDED AFTER SEEING RESULTS; dated note 21)", "",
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

# E4b: tighter windows (months 0-2 inside the window)
last <- c(W1 = mc("2025-09"), W2 = mc("2026-01"), W3 = mc("2026-05"))
ai <- unique(d[event > 0 & repo_name_str %in% ads_ok, .(repo = repo_name_str, window, ev = event)])
ai[, tight := ev <= last[window] - 2]
md <- c(md, "", sprintf("E4b keeps %d of %d adopters (W1 %d, W2 %d, W3 %d).", sum(ai$tight), nrow(ai),
        ai[window == "W1", sum(tight)], ai[window == "W2", sum(tight)], ai[window == "W3", sum(tight)]))
run_part("E4b", "E4b. Tighter windows (adoption month at most 2 months before the window's last month)",
         setNames(lapply(c("W1", "W2", "W3"), function(x) ai[window == x & tight == TRUE, repo]), c("W1", "W2", "W3")))

# E4c: per-size outcomes for RQ2 groups and RQ3 windows
s2 <- sz[repo %in% ads_ok & !is.na(lines)]
c1 <- as.numeric(quantile(s2$lines, 1 / 3, type = 1)); c2 <- as.numeric(quantile(s2$lines, 2 / 3, type = 1))
s2[, third := ifelse(lines <= c1, "small", ifelse(lines <= c2, "medium", "large"))]
run_part("E4c_RQ2", sprintf("E4c. RQ2 size groups, per-size outcomes (cuts %g and %g lines, as in the main run)", c1, c2),
         list(small = s2[third == "small", repo], medium = s2[third == "medium", repo], large = s2[third == "large", repo]))
run_part("E4c_RQ3", "E4c. RQ3 windows, per-size outcomes",
         setNames(lapply(c("W1", "W2", "W3"), function(x) ai[window == x, repo]), c("W1", "W2", "W3")))
fwrite(rbindlist(all_groups), file.path(out_dir, "groups.csv"))

# E2: one score per adopter (imputation by hand on log complexity per 1,000 lines)
y <- "complexity_per_kloc"
dd <- d[!is.na(get(y))]
dd[, treated := event > 0 & time >= event]
fit <- feols(as.formula(paste(y, "~ age + ncloc + contributors + stars + issues | repo_name + time")), data = dd[treated == FALSE], warn = FALSE, notes = FALSE)
post <- dd[treated == TRUE & time - event <= 3]
post[, pred := predict(fit, newdata = post)]
pre_size <- d[event > 0 & time == event - 1, .(repo = repo_name_str, ncloc_before = ncloc_raw)]
sc <- post[!is.na(pred), .(score = mean(get(y) - pred), months = .N), by = .(repo = repo_name_str, window)]
sc <- merge(sc, pre_size, by = "repo", all.x = TRUE)
sc <- merge(sc, ex[, .(repo, claude_share, n_commits, top_model)], by = "repo", all.x = TRUE)
sc[, score_pct := pct(score)]
n_small <- sc[is.na(ncloc_before) | ncloc_before < 1000, .N]
ranked <- sc[!is.na(ncloc_before) & ncloc_before >= 1000][order(score)]
fwrite(ranked, file.path(out_dir, "scores.csv"))
md <- c(md, "", "## E2. One score per adopter (complexity per 1,000 lines, months 0-3, actual vs predicted)", "",
        sprintf("Scored: %d adopters; left out with under 1,000 lines of code at month -1 (or no value): %d; no prediction possible: %d.",
                nrow(ranked), n_small, length(ads_ok) - nrow(sc)),
        sprintf("Median score %+.1f%%; middle half from %+.1f%% to %+.1f%%.", median(ranked$score_pct),
                quantile(ranked$score_pct, 0.25), quantile(ranked$score_pct, 0.75)),
        sprintf("Correlation of score with Claude share (Spearman): %.2f (%d adopters with a share).",
                cor(ranked$score, ranked$claude_share, method = "spearman", use = "complete.obs"), ranked[!is.na(claude_share), .N]),
        "", "Best 10 (complexity per line fell most):", "",
        sprintf("- %s (%s): %+.0f%%, Claude share %.0f%%, %s lines before", head(ranked, 10)$repo, head(ranked, 10)$window,
                head(ranked, 10)$score_pct, 100 * head(ranked, 10)$claude_share, format(head(ranked, 10)$ncloc_before, big.mark = ",")),
        "", "Worst 10 (complexity per line rose most):", "",
        sprintf("- %s (%s): %+.0f%%, Claude share %.0f%%, %s lines before", tail(ranked, 10)$repo, tail(ranked, 10)$window,
                tail(ranked, 10)$score_pct, 100 * tail(ranked, 10)$claude_share, format(tail(ranked, 10)$ncloc_before, big.mark = ",")))
writeLines(md, file.path(out_dir, "explore.md")); cat(md, sep = "\n")
