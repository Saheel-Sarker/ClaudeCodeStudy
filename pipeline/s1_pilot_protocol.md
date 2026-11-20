# S1 pilot: how long does a SonarQube scan take?

Status: DRAFT plan, nothing run yet. Written 2026-11-19. This is a timing test, not part of the study results.

## Purpose
Time the scanning step, so S2 can set the sample size and the scan budget (and R3.3 can decide whether the
fourth RQ3 time group is scanned). The real study scans each project about 10 times (one per month-end, about
6 months before and 4 after adoption), for each adopter and its 3 lookalikes.

## Projects
The five in `results/pilot_repos.txt` (picked by `pipeline/pick_pilot_repos.py`, seed 834): small TypeScript,
small Python, medium Go, medium Rust, very large Java (`oracle/fastr`). None has a CLAUDE.md. The test has
nothing to do with Claude Code or adoption dates.

## What is scanned
- Month-end snapshots for January to October 2026 (the last commit on or before each month-end; a month is
  skipped if the repository did not exist yet).
- The four smaller projects: all 10 snapshots. The very large one: 3 first (January, May, October); the rest
  only if each of those finishes well inside the time limit.
- Method follows the authors' package: check out the commit, run sonar-scanner, read the metrics from the
  SonarQube API (`scripts/run_sonarqube.py` in their package).

## What is recorded, and what is not
Recorded per scan: project, snapshot date, commit hash, seconds taken, lines of code, result (ok, timed out,
or failed with the reason), and memory use if available.
NOT recorded or looked at: warnings, complexity, duplication, or any other quality number. No study outcome is
computed, so the claim that none has been computed stays true.

## Setup
- SonarQube 25.4.0.105899-community (image already pulled). Docker limit: 8 GB and 4 CPUs (the existing
  `.wslconfig`); `vm.max_map_count` is 262144, which is enough.
- Analysis-engine memory starts at 2 GB. The authors' file sets 8 GB, which would not fit in Docker's 8 GB.
  Raise it only if the large project fails for lack of memory, and record the change.
- Cloned projects and the SonarQube database live in `C:\scan-data`, outside OneDrive. Only the timing file and
  the summary go in the project folder.
- Close heavy applications during the run (free memory was about 1 GB when checked).

## Limits and stop rules
- Time limit: 30 minutes per scan; a scan that exceeds it is stopped and recorded as "too slow".
- Stop the whole pilot if free disk space on `C:` falls under 50 GB, or if a scan hangs without progress.
- Do not run it while the machine is needed for other heavy work.

## From timing to sample size (S2)
The budget was set BEFORE reading any timings: scanning budget B = 100 hours of computer time, chosen by the
author on 2026-11-19. Basis: final report due Dec 2 (per the proposal's schedule, assumed still correct); about
5 days are needed after scanning for analysis and writing, and about 3 days before scanning for the pilot, the
count and the lookalike matching, leaving about 5 days (120 hours) at most; 100 hours leaves a margin for
crashes. Scans must be resumable, so a crash costs only the scan in progress.
Cost of one adopter with its lookalikes = (1 + 3) projects x 10 snapshots x average minutes per scan, taken
from the pilot (use the larger of the medium-project average and the average over all five, to be cautious).
Affordable adopters = B / cost per adopter. If that is below about 150, use the fallback in the proposal: a
smaller sample, and RQ3 reported as a description only (each time group needs at least 50 treated projects).

## Outputs
`data/interim/pilot_timings.csv` (not in git) and `results/s1_pilot_summary.txt` (in git).

## Open decisions for the author
1. Whether any of the five picks should be swapped (see the notes in `results/pilot_repos.txt`).

## Assumptions made while running (2026-11-19, by Claude on the author's instruction "run on your own assumptions")
1. The SonarQube database sits in Docker named volumes (`sonarqube_data`, `sonarqube_extensions`,
   `sonarqube_logs`), not in `C:\scan-data` as the plan said. Reason: Elasticsearch inside SonarQube is unreliable on
   Windows bind-mounted folders. Named volumes live in Docker's own disk, outside OneDrive. Clones are in
   `C:\scan-data\clones`.
2. SonarQube listens on `127.0.0.1:9000` only (it started with a default password). The admin password was changed
   and a token created; both are in `.env` (git-ignored), never printed.
3. The scanner is `sonarsource/sonar-scanner-cli`, pulled as "latest" on 2026-11-19 and pinned by digest
   `sha256:6e6eca4d552695a98fb7dab84f0c1bd0885ebbfe272654d1552e24bd7f452d51` in the runner.
4. The scan follows the authors' script: one SonarQube project per repository with the month as its version; flags
   `sonar.sources=.`, `sonar.java.binaries=.`, `sonar.scm.disabled=true`.
5. A month whose month-end commit is the same as the previous month's is not rescanned (recorded as "skipped").
   Dormant projects therefore need fewer than 10 scans. Whether the real study rescans such months is undecided.
6. "Scan time" = the scanner container's run time plus the wait for the server to process the report. The server's
   own processing time is recorded separately.
7. Memory is a snapshot of the SonarQube container after each scan, not a peak.
8. Source folders are bind-mounted from Windows into the scanner container. File access across that boundary is
   slower than native Linux, so timings may be pessimistic. Not tested against the alternative.
9. The very large project continues past its first 3 snapshots only if all 3 succeeded in under 10 minutes each.
10. Before each checkout: `git reset --hard` and `git clean -fdx`.
11. The language mix of each project (SonarQube's `ncloc_language_distribution`) is recorded as size information.
12. A one-snapshot smoke test on `mopidy/mopidy-spotify` was run first. Its rows and a test project in SonarQube
    were deleted before the real run.
13. The first list of five turned out to be dormant and tiny (one distinct commit all year, 800 to 5,000 lines), so
    it needed one scan per project instead of ten, and could not size the study. It was kept as
    `results/pilot_repos_v1_dormant.txt`, and its three finished scans as `data/interim/pilot_timings_v1_dormant.csv`
    (mopidy-spotify 18.8 s / 4,942 lines; pollen 24.2 s / 882; alicloud-tools 12.9 s / 802; all ok). They count only as a
    smoke test: they show that Python, TypeScript and Go scan, and nothing about study-sized projects.
14. On 2026-11-19 the projects were re-picked (version 2) with an activity rule: commits in at least 8 of the 10
    months January to October 2026, 10 to 5,000 stars, pushed since 2026-10-01, no CLAUDE.md, none of the first five.
    The new list is `results/pilot_repos.txt`. The run's first three snapshots rule for the very large project is
    unchanged. Repo size is only a rough guide to code size, so the real line counts come from the scans.

## Results (pilot run 2026-11-19; written by Claude from data/interim/pilot_timings.csv)
- 35 scans, all successful: no failures and no timeouts. Only time and size were recorded.
- Per project (seconds per scan, lines of code counted by SonarQube):
  devcontainers/cli (TypeScript) 1 scan, 71 s, 22,272 lines | Python-Markdown/markdown (Python) 8 scans, 39-46 s,
  28,000-29,900 | frain-dev/convoy (Go) 7 scans, 239-275 s, 160,000-214,000 | tach-org/tach (mostly Rust) 9 scans,
  39-42 s, about 6,900 | Wisser/Jailer (Java) 10 scans, 140-175 s, 245,000-282,000.
- Languages: TypeScript, Python, Go and Java are analysed. RUST IS NOT: tach is mostly Rust but SonarQube counted
  only its Python and TypeScript (py=6,227, ts=579), no Rust. This is one project and an inference, but it is the
  same server version the authors used, so Rust repositories would be only partly measured in their study too.
- Time per scan has a floor of about 35-40 s even for tiny projects (tach, 7,000 lines, took 39 s; markdown, 28,000
  lines, 41 s), then grows with size and language. The scanner takes most of it (median 35-246 s); the server's
  processing takes 4-17 s.
- SonarQube's container memory crept from 3.13 to 3.48 GiB over the 35 scans.
- Sample-size rule, applied as written before any timing was read: mean minutes per scan 2.0 (all five) and 2.3
  (medium projects); the larger, 2.3, is used. One adopter with 3 lookalikes = 40 scans = 1.5 hours. Budget 100 h
  gives about 66 adopters. That is below about 150, so the proposal's fallback applies (a smaller sample; RQ3
  described, not tested). The author still has to confirm this decision (step S2).
- Caveats: only 5 projects; real study projects may be smaller or larger. Docker on Windows adds file-access
  overhead, and the scanner probably re-downloads its analysers on every run (a guess, untested), so a native or
  cached setup might lower the floor. If lookalikes are shared between adopters, as the paper seems to have done
  (1,380 controls for 806 adopters), one adopter costs about 2.7 projects, not 4, which gives roughly 98 adopters.
- BUG found at review: after a killed run, the runner looked for month-end commits from the clone's checked-out
  commit, not the branch tip, so later months looked unchanged and were wrongly skipped (9 months of
  devcontainers/cli and 3 of convoy). Fixed in the runner (it now uses origin/HEAD). The 12 wrong rows were removed
  (backup: data/interim/pilot_timings_before_skip_fix.csv). Those 12 snapshots still need scanning. The timing
  statistics above use only the 35 scans that ran.

## Native results (no Docker, no WSL), 2026-11-19 (written by Claude from data/interim/pilot_timings_native.csv)
- 47 scans, all successful, no failures or timeouts. Same SonarQube 25.4.0.105899 files, scanner 8.4.0.16527, Java 21.
- Line counts match the Docker pilot on every snapshot checked (28,026 / 28,099 / 28,144 / 28,144 for markdown).
- Seconds per scan (median, native): markdown 60, devcontainers/cli 65, tach 53, convoy 341, Jailer 347 (Docker one
  scanner at a time: 41, 71, 39, 258, 157). Small projects are about the same or a little slower natively; the two big
  projects were slower mainly because they ran two at a time.
- Two scanners at once (`--workers 2`): 29 scans (convoy, tach, Jailer) took 66.7 minutes of wall-clock time, about
  2.3 minutes per scan overall. Running the same scans one at a time in Docker would have taken about 75 minutes
  (sum of the Docker medians), and about 95 natively, so two scanners were roughly 1.4 times faster than one, not
  twice as fast. This baseline is an estimate, not a measured rerun.
- Native memory: SonarQube's Java processes held about 2.5 to 2.7 GB between scans.
- Effect on the sample-size rule: about 2.3 minutes of wall-clock time per scan, as before.
