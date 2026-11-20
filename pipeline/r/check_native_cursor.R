# Check that native Windows R reproduces the Docker replication (R1.1) on the authors' Cursor data.
# Same data preparation and specification as the authors' notebooks/DiffInDiffBorusyak.Rmd (load_data + static effects).
# Output: results/native_check_cursor.csv, compared with replication/out/static_estimates.csv.
suppressPackageStartupMessages({ library(didimputation); library(data.table); library(dplyr) })
src <- "C:/Users/sahee/OneDrive/Desktop/CursorStudy/CursorStudy/data"
panel_data <- fread(file.path(src, "panel_event_monthly.csv"))
panel_data$repo_name <- as.numeric(factor(panel_data$repo_name))
panel_data$time <- as.numeric(gsub("-", "", panel_data$time))
panel_data$event[!is.na(panel_data$event)] <- as.numeric(gsub("-", "", panel_data$event[!is.na(panel_data$event)]))
panel_data$event[is.na(panel_data$event)] <- 0
panel_data <- panel_data[panel_data$event < 202401 | (panel_data$event > 202407 & panel_data$event <= 202503)]
panel_data$event <- as.integer(panel_data$event)
panel_data$quality_warnings <- panel_data$code_smells + panel_data$vulnerabilities + panel_data$bugs
for (v in c("commits", "lines_added", "quality_warnings", "cognitive_complexity", "duplicated_lines_density",
            "age", "contributors", "stars", "issues")) panel_data[[v]] <- log(panel_data[[v]] + 1)
outs <- c("commits", "lines_added", "quality_warnings", "duplicated_lines_density", "cognitive_complexity")
res <- rbindlist(lapply(outs, function(v) {
  r <- did_imputation(data = panel_data, yname = v, gname = "event", tname = "time", idname = "repo_name",
                      first_stage = ~ age + ncloc + contributors + stars + issues | repo_name + time)
  data.table(outcome = v, estimate = r$estimate[r$term == "treat"], std.error = r$std.error[r$term == "treat"])
}))
docker <- fread("C:/Users/sahee/OneDrive/Desktop/proposal/replication/out/static_estimates.csv")[, .(outcome, docker_est = estimate, docker_se = std.error)]
cmp <- merge(res, docker, by = "outcome")
cmp[, `:=`(diff_est = estimate - docker_est, diff_se = std.error - docker_se, pct = 100 * (exp(estimate) - 1))]
fwrite(cmp, "C:/Users/sahee/OneDrive/Desktop/proposal/results/native_check_cursor.csv")
print(cmp, digits = 6)
cat(if (all(abs(cmp$diff_est) < 1e-6 & abs(cmp$diff_se) < 1e-6)) "MATCH: native equals Docker to 6 decimals\n" else "DIFFERENT: see table\n")
