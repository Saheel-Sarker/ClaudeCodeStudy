#!/usr/bin/env python3
"""
Panel covariates for study projects that the matching tables do not contain (step S5, panel; added 2026-11-28).

panel_covariates_bq.py reads the small per-project tables built for matching (match.repo_month, match.adopter_month).
Two adopters are not in them (gpsaggese/helpers, u-gems/u-attributes; found 2026-11-28). This script reads GH Archive
directly for every study project still missing from data/raw/panel/covariates.parquet, with the same query and the
same definitions as matching (match_lookalikes.adopters_sql: stars = WatchEvent count in the month, issues = IssuesEvent
count in the month, first event since 2024-01 for age; months 2024-01 to 2026-10), and appends the rows.

Cost: about 205 GB read whatever the number of repositories (BigQuery bills the columns read, not the rows found).
The author's account used its free 1 TB for November 2026, so the script refuses to run before 2026-12-01 (free tier
resets) unless --force is given. --dry-run only reports the bytes.

Run with: C:/scan-data/venv-matching/Scripts/python.exe pipeline/covariates_direct_gharchive.py [--dry-run] [--force]
"""
import argparse
import csv
import os
import sys
from datetime import date

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca
import match_lookalikes as ml

OUT = os.path.join(ca.ROOT, "data", "raw", "panel", "covariates.parquet")
FREE_FROM = date(2026, 12, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--projects", default=os.path.join(ca.INTERIM_DIR, "study_projects.csv"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="run before 2026-12-01 (billed)")
    a = ap.parse_args()
    with open(a.projects, newline="", encoding="utf-8") as f:
        study = sorted({r["full_name"] for r in csv.DictReader(f)})
    have = pd.read_parquet(OUT)
    missing = sorted(set(study) - set(have.repo_name))
    print(f"study projects: {len(study)}; with covariates: {len(study) - len(missing)}; missing: {len(missing)} {missing}")
    if not missing:
        return
    if not a.dry_run and date.today() < FREE_FROM and not a.force:
        sys.exit(f"not run: before {FREE_FROM} this query is billed (November's free tier is used); use --dry-run, "
                 "or --force to run and pay")
    bigquery, client, project = ml.bq_client()
    sql = f"SELECT repo_name, ym, n_stars, n_issues, first_event FROM ({ml.adopters_sql()})"
    cfg = bigquery.QueryJobConfig(query_parameters=[bigquery.ArrayQueryParameter("repos", "STRING", missing)],
                                  dry_run=a.dry_run, use_query_cache=False)
    job = client.query(sql, job_config=cfg)
    if a.dry_run:
        print(f"the query would read {job.total_bytes_processed / 1e9:.1f} GB")
        return
    df = job.result().to_dataframe()
    print(f"read {(job.total_bytes_processed or 0) / 1e9:.1f} GB; {len(df)} repo-months for "
          f"{df['repo_name'].nunique()} of {len(missing)} missing projects")
    still = sorted(set(missing) - set(df.repo_name))
    if still:
        print(f"no GH Archive events since 2024-01 for: {still} (they stay without covariates; build_panel logs them)")
    out = pd.concat([have, df[have.columns]], ignore_index=True)
    out = out.sort_values(["repo_name", "ym"]).drop_duplicates(["repo_name", "ym"])
    out.to_parquet(OUT)
    print(f"wrote {len(out):,} repo-months for {out['repo_name'].nunique()} projects -> {OUT}")


if __name__ == "__main__":
    main()
