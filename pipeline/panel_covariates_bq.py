#!/usr/bin/env python3
"""
Panel covariates from GH Archive (step S5, panel): monthly stars and issues, and the first event date (for age), for
every study project. Read from the BigQuery tables built for matching (match.repo_month and match.adopter_month, events
from 2024-01 onward), so no new GH Archive scan is needed.

Definitions follow the authors' scripts/fetch_gharchive.py: stars = WatchEvent count in the month, issues = IssuesEvent
count in the month, age = days from the repository's first GH Archive event to the end of the month (here first event
since 2024-01, the same limit as matching).

Output: data/raw/panel/covariates.parquet (repo_name, ym, n_stars, n_issues, first_event)
Run with: C:/scan-data/venv-matching/Scripts/python.exe pipeline/panel_covariates_bq.py [--dry-run]
"""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca
import match_lookalikes as ml

OUT = os.path.join(ca.ROOT, "data", "raw", "panel", "covariates.parquet")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--projects", default=os.path.join(ca.INTERIM_DIR, "study_projects.csv"))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    with open(a.projects, newline="", encoding="utf-8") as f:
        repos = sorted({r["full_name"] for r in csv.DictReader(f)})
    bigquery, client, project = ml.bq_client()
    sql = f"""
SELECT repo_name, ym, n_stars, n_issues, first_event FROM `{project}.match.repo_month` WHERE repo_name IN UNNEST(@repos)
UNION ALL
SELECT repo_name, ym, n_stars, n_issues, first_event FROM `{project}.match.adopter_month` WHERE repo_name IN UNNEST(@repos)
"""
    cfg = bigquery.QueryJobConfig(query_parameters=[bigquery.ArrayQueryParameter("repos", "STRING", repos)],
                                  dry_run=a.dry_run, use_query_cache=False)
    job = client.query(sql, job_config=cfg)
    if a.dry_run:
        print(f"{len(repos)} projects; the query would read {job.total_bytes_processed / 1e9:.2f} GB")
        return
    df = job.result().to_dataframe()
    print(f"{len(repos)} projects; read {(job.total_bytes_processed or 0) / 1e9:.2f} GB")
    df = df.sort_values(["repo_name", "ym"]).drop_duplicates(["repo_name", "ym"])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    df.to_parquet(OUT)
    print(f"wrote {len(df):,} repo-months for {df['repo_name'].nunique()} of {len(repos)} projects -> {OUT}")


if __name__ == "__main__":
    main()
