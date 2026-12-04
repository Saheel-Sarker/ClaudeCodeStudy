# ADDED AFTER SEEING RESULTS (2026-12-04; change-log C-023). The per-size check of C-022, run on the authors' Cursor data
# so Cursor and Claude Code can be compared on the same measures.
# Data preparation and model exactly as the authors' DiffInDiffBorusyak.Rmd (copied from check_native_cursor.R, which
# reproduces Table 2), including their month encoding. Outcomes: project size, warnings and complexity per 1,000 lines
# (log(x+1)), plus the two totals as a sanity check (should equal Table 2: +30.26% and +41.64%).
# Months with 0 lines of code have no per-size value and are left out of the per-size outcomes only.
# Usage: Rscript pipeline/r/posthoc_per_size_cursor.R -> results/analysis_posthoc/per_size_cursor.md and .csv
suppressPackageStartupMessages({ library(didimputation); library(data.table) })
src <- "C:/Users/sahee/OneDrive/Desktop/CursorStudy/CursorStudy/data"
out_dir <- "results/analysis_posthoc"; dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)
p <- fread(file.path(src, "panel_event_monthly.csv"))
p$repo_name <- as.numeric(factor(p$repo_name))
p$time <- as.numeric(gsub("-", "", p$time))
p$event[!is.na(p$event)] <- as.numeric(gsub("-", "", p$event[!is.na(p$event)]))
p$event[is.na(p$event)] <- 0
p <- p[p$event < 202401 | (p$event > 202407 & p$event <= 202503)]
p$event <- as.integer(p$event)
p[, w := code_smells + vulnerabilities + bugs]
n_rows <- nrow(p); n0 <- p[ncloc == 0, .N]
p[, warnings_per_kloc := ifelse(ncloc > 0, 1000 * w / ncloc, NA_real_)]
p[, complexity_per_kloc := ifelse(ncloc > 0, 1000 * cognitive_complexity / ncloc, NA_real_)]
p[, size := ncloc]
p[, quality_warnings := w]
for (v in c("size", "warnings_per_kloc", "complexity_per_kloc", "quality_warnings", "cognitive_complexity",
            "age", "contributors", "stars", "issues")) p[[v]] <- log(p[[v]] + 1)
Y <- c(quality_warnings = "Warnings, total (sanity: paper +30.26%)", cognitive_complexity = "Complexity, total (sanity: paper +41.64%)",
       size = "Project size (lines of code)", warnings_per_kloc = "Warnings per 1,000 lines", complexity_per_kloc = "Complexity per 1,000 lines")
Z <- 1.96; pct <- function(b) 100 * (exp(b) - 1)
res <- rbindlist(lapply(names(Y), function(y) {
  r <- did_imputation(data = p[!is.na(get(y))], yname = y, gname = "event", tname = "time", idname = "repo_name",
                      first_stage = ~ age + ncloc + contributors + stars + issues | repo_name + time)
  r <- r[r$term == "treat", ]
  data.table(outcome = y, estimate = r$estimate, std.error = r$std.error)
}))
res[, `:=`(pct = pct(estimate), pct_lo = pct(estimate - Z * std.error), pct_hi = pct(estimate + Z * std.error))]
fwrite(res, file.path(out_dir, "per_size_cursor.csv"))
md <- c("# Per-size check on the Cursor data (ADDED AFTER SEEING RESULTS; C-023)", "",
        sprintf("Authors' panel after their filters: %d rows; months with 0 lines of code (left out of per-size outcomes): %d.", n_rows, n0), "",
        "| Outcome | Overall effect [95% range] |", "|---|---|",
        sprintf("| %s | %+.1f%% [%+.1f, %+.1f] |", Y[res$outcome], res$pct, res$pct_lo, res$pct_hi))
writeLines(md, file.path(out_dir, "per_size_cursor.md")); cat(md, sep = "\n")
