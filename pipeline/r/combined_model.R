# Combined model of window, CLAUDE.md size and LLM label (dated note 22, ADDED AFTER SEEING RESULTS).
# Step 1: imputation by hand (as didimputation) -> one score per adopter = mean of (actual - predicted) after adoption.
# Step 2: weighted least squares of scores on window + size third + label. Bootstrap over repositories for ranges.
# Usage: Rscript pipeline/r/combined_model.R [n_boot]   (writes results/analysis/combined/)
suppressPackageStartupMessages({ library(didimputation); library(data.table); library(fixest) })
a <- commandArgs(trailingOnly = TRUE)
B <- if (length(a) >= 1) as.integer(a[1]) else 499L
out_dir <- "results/analysis/combined"; dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)
md <- character()
# say(): an empty argument starts a new line (as in run_analysis.R)
say <- function(...) { a <- vapply(list(...), function(x) paste(as.character(x), collapse = ""), "")
  s <- paste0(ifelse(a == "", "\n", a), collapse = ""); cat(s, "\n"); md <<- c(md, s) }
pct <- function(b) 100 * (exp(b) - 1)

# ---- sample: same rules as run_analysis.R (dated note 7) -----------------------------------------------------------
raw <- fread("data/interim/panel_monthly.csv", colClasses = list(character = c("repo_name", "time", "event", "role", "window", "sample", "language")))
mt  <- fread("data/interim/matches.csv", colClasses = list(character = c("adopter", "control_1", "control_2", "control_3", "language")))
ctrl_long <- melt(mt[, .(adopter, control_1, control_2, control_3)], id.vars = "adopter", value.name = "control")[!is.na(control) & control != "", .(adopter, control)]
complete <- raw[, .(ok = all(!is.na(ncloc) & !is.na(cognitive_complexity))), by = repo_name][ok == TRUE, repo_name]
ads_all <- unique(raw[role == "adopter" & window %in% c("W1", "W2", "W3"), repo_name])
ok_ctrl <- ctrl_long[control %in% complete]
ads_ok <- intersect(intersect(ads_all, complete), unique(ok_ctrl$adopter))
ctrl_ok <- unique(ok_ctrl[adopter %in% ads_ok, control])
say("# Combined model (dated note 22, added after seeing results)", "")
say("- adopters: ", length(ads_ok), "; lookalikes: ", length(ctrl_ok), "; bootstrap redraws: ", B)

mc <- function(s) as.numeric(substr(s, 1, 4)) * 12 + as.numeric(substr(s, 6, 7))   # dated note 5
P <- raw[repo_name %in% c(ads_ok, ctrl_ok)]
P[, time_n := mc(time)][, event_n := ifelse(event == "" | is.na(event), 0, mc(event))]
P[, quality_warnings := code_smells + vulnerabilities + bugs]
for (v in c("quality_warnings", "cognitive_complexity", "age", "contributors", "stars", "issues")) P[[v]] <- log(P[[v]] + 1)
P[, golf := quality_warnings + cognitive_complexity]
P[, treated := event_n > 0 & time_n >= event_n]
Y <- c(warnings = "quality_warnings", complexity = "cognitive_complexity", combined = "golf")

# ---- adopter groups ------------------------------------------------------------------------------------------------
sz <- fread("data/interim/rq2_sizes.csv")[repo %in% ads_ok & !is.na(lines)]
c1 <- as.numeric(quantile(sz$lines, 1 / 3, type = 1)); c2 <- as.numeric(quantile(sz$lines, 2 / 3, type = 1))
sz[, size := factor(ifelse(lines <= c1, "small", ifelse(lines <= c2, "medium", "large")), levels = c("small", "medium", "large"))]
lb <- fread("data/interim/rq2_llm_labels.csv")[, .(repo, label = factor(ifelse(tolower(trimws(rating)) == "yes", "Yes", "not Yes"), levels = c("not Yes", "Yes")))]
win <- unique(P[event_n > 0, .(repo = repo_name, window = factor(window, levels = c("W1", "W2", "W3")))])
G <- merge(merge(win, sz[, .(repo, size)], by = "repo"), lb, by = "repo")
say("- size cuts: ", c1, " and ", c2, " lines; adopters with window, size and label: ", nrow(G))
tab <- dcast(G[, .N, by = .(window, size)], window ~ size, value.var = "N", fill = 0)
say("", "Window x size (adopters):", "", "| window | small | medium | large |", "", "|---|---|---|---|")
for (i in seq_len(nrow(tab))) say("| ", tab$window[i], " | ", tab$small[i], " | ", tab$medium[i], " | ", tab$large[i], " |")
if (any(as.matrix(tab[, -1]) < 20)) say("- NOTE: a window x size cell has fewer than 20 adopters")

# ---- step 1: scores --------------------------------------------------------------------------------------------------
scores <- function(D) {
  res <- list()
  for (nm in names(Y)) {
    y <- Y[[nm]]
    fit <- feols(as.formula(paste(y, "~ age + ncloc + contributors + stars + issues | id + time_n")), data = D[treated == FALSE], warn = FALSE, notes = FALSE)
    post <- D[treated == TRUE]
    post[, pred := predict(fit, newdata = post)]
    res[[nm]] <- post[!is.na(pred), .(score = mean(get(y) - pred), months = .N, outcome = nm), by = .(id, repo = repo_name)]
  }
  rbindlist(res)
}
fit_model <- function(S, form) {
  d <- merge(S, G, by = "repo")
  rbindlist(lapply(names(Y), function(nm) { m <- lm(form, data = d[outcome == nm], weights = months)
    data.table(outcome = nm, term = names(coef(m)), b = unname(coef(m))) }))
}
FA <- score ~ window + size + label
FB <- score ~ window + size

P[, id := repo_name]
S0 <- scores(P)
# test (dated note 22): hand imputation vs didimputation on the same full sample, unweighted
say("", "## Test: hand imputation vs didimputation (full sample, unweighted)", "")
Pd <- copy(P)[, `:=`(rid = as.numeric(factor(repo_name)), ev = as.integer(event_n))]
ok_all <- TRUE
for (nm in names(Y)) {
  r <- did_imputation(data = Pd, yname = Y[[nm]], gname = "ev", tname = "time_n", idname = "rid",
                      first_stage = ~ age + ncloc + contributors + stars + issues | rid + time_n)
  s <- S0[outcome == nm]; hand <- pct(weighted.mean(s$score, s$months)); pkg <- pct(r$estimate[1])
  ok <- abs(hand - pkg) < 0.1; ok_all <- ok_all && ok
  say("- ", nm, ": hand ", sprintf("%+.2f%%", hand), ", didimputation ", sprintf("%+.2f%%", pkg), if (ok) " (match)" else " (MISMATCH)")
}
if (!ok_all) { writeLines(md, file.path(out_dir, "summary.md")); stop("test failed: hand imputation does not match didimputation") }

# group means for the record, next to the locked group estimates in results/analysis/summary.md
gm <- merge(S0, G, by = "repo")
say("", "Group means from the one shared model (locked estimates refit within each group, so they differ a little):", "")
for (f in c("window", "size", "label")) for (nm in names(Y)) {
  x <- gm[outcome == nm, .(v = pct(weighted.mean(score, months))), by = f]; setorderv(x, f)
  say("- ", nm, " by ", f, ": ", paste(sprintf("%s %+.1f%%", x[[f]], x$v), collapse = "; ")) }

# ---- step 2 + bootstrap ---------------------------------------------------------------------------------------------
est0 <- rbind(fit_model(S0, FA)[, model := "A: window + size + label"], fit_model(S0, FB)[, model := "B: window + size"])
set.seed(20261214)
ad_ids <- ads_ok; ct_ids <- ctrl_ok
boot <- vector("list", B)
for (k in seq_len(B)) {
  dr <- c(sample(ad_ids, replace = TRUE), sample(ct_ids, replace = TRUE))
  idx <- data.table(repo_name = dr, id = paste0(dr, "#", seq_along(dr)))
  D <- merge(P[, !"id"], idx, by = "repo_name", allow.cartesian = TRUE)
  Sk <- tryCatch(scores(D), error = function(e) NULL)
  if (is.null(Sk)) next
  boot[[k]] <- rbind(fit_model(Sk, FA)[, model := "A: window + size + label"], fit_model(Sk, FB)[, model := "B: window + size"])[, draw := k]
  if (k %% 50 == 0) cat("bootstrap", k, "of", B, "\n")
}
bt <- rbindlist(boot)
say("", "- bootstrap redraws that ran: ", uniqueN(bt$draw), " of ", B)
rng <- bt[, .(lo = quantile(b, 0.025, na.rm = TRUE), hi = quantile(b, 0.975, na.rm = TRUE)), by = .(model, outcome, term)]
res <- merge(est0, rng, by = c("model", "outcome", "term"))[term != "(Intercept)"]
res[, `:=`(pct = pct(b), pct_lo = pct(lo), pct_hi = pct(hi), clear = lo > 0 | hi < 0)]
fwrite(res, file.path(out_dir, "combined_estimates.csv")); fwrite(S0, file.path(out_dir, "adopter_scores.csv"))

say("", "## Results: difference from the reference group, holding the other factors fixed", "",
    "Reference groups: W1, small, not Yes. Lower is better.", "")
for (mo in unique(res$model)) {
  say("### Model ", mo, "", "", "| term | warnings | complexity | combined |", "", "|---|---|---|---|")
  for (tm in unique(res[model == mo, term])) {
    cell <- function(nm) { r <- res[model == mo & term == tm & outcome == nm]
      sprintf("%+.1f%% [%+.1f, %+.1f]%s", r$pct, r$pct_lo, r$pct_hi, if (r$clear) " clear" else "") }
    say("| ", tm, " | ", cell("warnings"), " | ", cell("complexity"), " | ", cell("combined"), " |") }
  say("")
}
writeLines(md, file.path(out_dir, "summary.md"))
