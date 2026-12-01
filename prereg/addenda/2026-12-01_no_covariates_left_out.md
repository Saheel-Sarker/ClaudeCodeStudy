# Dated note 18 (2026-12-01): adopters with no GH Archive activity are left out

Applies to the panel (step S5) and the main tests. Written before any outcome exists: no commits, lines added,
warnings, complexity or duplication value has been computed or looked at for any Claude Code repository. Seen when
writing: which projects lack covariates, and the query's row count (0) only. Decided by the author on 2026-12-01.

## What was found
Two adopters have no covariates: gpsaggese/helpers (W1) and u-gems/u-attributes (W3). A direct GH Archive query for
every study project missing from data/raw/panel/covariates.parquet (pipeline/covariates_direct_gharchive.py, run
2026-12-01) found no events under either name since 2024-01. GitHub lists both under these names today. The likely
cause is an earlier rename or transfer: GH Archive records the name in use at the time of each event. This was not
checked further.

## Rule
- An adopter with no covariate rows is left out of the panel and of every test.
- Its lookalikes stay, since lookalikes are shared across adopters.
- build_panel.py logs the number and names of the adopters left out by this rule. The report gives the count.
- No further query is run to find these projects under other names.

## Why
The model needs age, lines of code, contributors, stars and issues for every month (He et al., Section 3.2). Without
them the project cannot take part, and R would drop it without saying so. Leaving it out by a written rule makes the
drop visible. It affects 2 of about 300 adopters, one each in W1 and W3. He et al. do not say how they handled
projects without GH Archive data. A second search by permanent repository ID could find the two (about 205 GB, still
within the free tier). It was not run because it would recover only 2 projects.

## Changes after commit
None.
