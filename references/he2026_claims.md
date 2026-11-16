# He et al. (MSR '26): claims this project depends on

Source: He, Miller, Agarwal, Kästner, Vasilescu. "Speed at the Cost of Quality: How Cursor AI
Increases Short-Term Velocity and Long-Term Complexity in Open-Source Projects." MSR '26.
doi:10.1145/3793302.3793349, arXiv:2511.04427v3. License: CC BY 4.0.

Files: `he2026_claims.pdf` (the paper, gitignored), `he2026_fulltext.txt` (raw `pdftotext` output).

How to use this file
- Quoted blocks are verbatim from the paper. Everything else is a paraphrase, marked (paraphrase).
- Cite section or table numbers, not page numbers (not recorded here).
- The text extraction garbles all equations. For anything mathematical (Equations 1 to 5), open the PDF.
- Re-check any number against the PDF before it goes into the report or slides.

## 1. Headline results (verbatim)

Table 2 (Borusyak et al. estimated ATT; outcomes are log-transformed, so percent change = 100(e^beta - 1)%):

| Outcome | Estimate (Std. Error) | Percentage Change |
|---|---|---|
| Commits | 0.0260 (0.0429) | +2.63% (±4.40%) |
| Lines Added | 0.2514 (0.1063) | +28.58% (±13.7%) |
| Static Analysis Warnings | 0.2644 (0.0511) | +30.26% (±6.66%) |
| Duplicated Lines Density | 0.0679 (0.0448) | +7.03% (±4.79%) |
| Code Complexity | 0.3481 (0.0538) | +41.64% (±7.62%) |

Section 4.1.1 (Development Velocity):
> On average, Cursor adoption has a modestly significant positive impact on development velocity,
> particularly in terms of code production volume: Lines added increase by about 28.6% (Table 2).
> There is no statistically significant effect for the volume of commits. The horizon-average
> treatment effect estimations (Figure 3) reveal important temporal patterns that explain these
> differences: The only significant development velocity gain is in the first two months post Cursor
> adoption. The models estimate a 55.4% increase in commits in the first month, a 14.5% increase in
> commits in the second month, a 281.3% increase in lines added in the first month, and a 48.4%
> increase in lines added in the second month, respectively.

Section 4.1.2 (Software Quality):
> On average (Table 2), static analysis warnings increase significantly by 30.3%, and code
> complexity increases by 41.6%. The effect on duplicate line density is insignificant. The
> horizon-average treatment effect estimates (Figure 3) reveal that the increase in the two outcome
> metrics persists beyond the initial adoption period, contrasting the transient velocity gains.

Section 4.1 (pre-trend tests):
> All outcome variables pass the heteroscedasticity- and cluster-robust Wald tests [29] at the
> 0.05 level (i.e., passing pre-trend tests).

Our reproduction of these numbers: `results/paper_vs_ours.md`.

## 2. Design facts a replication has to match (paraphrase unless quoted)

Adopters (Section 3.1.2)
- Found with the GitHub code search API for `.cursorrules` files or `.cursor` folders, split into
  size intervals until each query returned fewer than 1,000 results.
- 23,308 Cursor files in 3,306 non-fork repositories as of March 2025.
- Filter: at least 10 stars at collection time ("a threshold achieving 97% precision in identifying
  engineered projects"). Result: 806 repositories, adoption dates January 2024 to March 2025, still
  on GitHub in August 2025.
- Top languages: TypeScript 366, Python 118, JavaScript 60, Go 36, Rust 24.
- Adoption date = when the configuration file appears in git history.

Controls (Section 3.1.3)
- Population: all GitHub repositories with at least 10 stars. Monthly series from GHArchive: age,
  active users, stars, forks, releases, pull requests, issues, comments, total events.
- Propensity score by logistic regression with lagged covariates (6 monthly lags plus cumulative
  history); at most 10,000 candidates sampled per adoption month; AUC 0.83 to 0.91.
- 1:3 nearest-neighbor matching, same primary language. Adoption months used for matching:
  August 2024 to March 2025.

Panel (Section 3.2)
- Observation window January 2024 to August 2025.
- Quote: "This ensures that there are at least six months of observations pre- and post-adoption for
  the treatment group". The panel is unbalanced.
- Outcomes: commits, lines added (version control); static analysis warnings, duplicated line
  density, cognitive complexity (local SonarQube Community server).
- Covariates: lines of code, age (days), contributors, stars, issues opened. Issue comments were
  dropped because of correlation with issues (Pearson r > 0.7).

Estimation (Section 3.3)
- Borusyak et al. imputation estimator is the main one. TWFE and Callaway and Sant'Anna are in the
  Appendix as robustness checks.
- Pre-trend test: Wald test on leads h = -6 to -2; h = -1 is dropped because of possible anticipation.
- Horizon h = 0 is the first month after adoption in the paper's wording ("first month").

## 3. Threats the authors state (Section 3.5, paraphrase)
- Adoption is observed only through committed config files, so estimates are intent-to-treat.
- No data on which model or Cursor version each repository used (they argue this does not compromise validity).
- Imperfect matching; unobserved confounders remain.
- Contamination from other AI tools in both groups. Section 4.3 counts 382 treatment repositories
  with signs of other tools: 345 GitHub Copilot, 63 Claude Code, 37 Windsurf, 13 Cline, 2 OpenHands.
- External validity: other agents, proprietary code, languages beyond JS/TS/Python.
  Quote: "We encourage future replications and additional investigations of state-of-the-art LLM
  coding tools as they roll out."

## 4. Places where this project differs from the paper (my reading, not the paper's)
These are decisions to confirm and defend, not facts from the paper.
- Follow-up: the paper requires at least 6 months pre and post observations; the proposal and the
  RQ3 pre-registration use at least 4 months of follow-up (and at least 6 months of prior history).
- Population and period: Claude Code adopters (CLAUDE.md) from March 2025 to mid-2026, not Cursor
  adopters from January 2024 to March 2025.
- Control contamination: the paper kept contaminated repositories and ran robustness subsets; the
  proposal excludes controls that have agent config files or Claude commit trailers.
- Model generations (RQ3) and config-file quality (RQ2) do not appear in the paper.
