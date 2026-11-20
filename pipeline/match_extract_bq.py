#!/usr/bin/env python3
"""
Lookalike matching, part 1 (step S3): pull monthly activity for GitHub repositories from the public GitHub
Archive in BigQuery, as the authors did (their scripts/fetch_gharchive_control.py and matching_complex.py).

What it builds: one table, `<project>.match.repo_month`, with one row per repository and month holding the
paper's covariates: distinct users, stars (WatchEvent), forks, releases, pull requests, issues, comments, total
events, and the first event in the window (used for age). Only repositories with at least 10 stars (WatchEvents)
in the window are kept; this stands in for the paper's "at least 10 stars ever".

Approximation (state it in the report): the window starts 2024-01, not at the beginning of GitHub, so "everything
earlier" and "age" are limited to events seen since 2024-01.

Cost: it reads only 4 columns (repo name, type, actor id, created_at) of each monthly table. A dry run reports the
bytes before anything runs. The free BigQuery sandbox allows 1 TiB of queries a month and never bills (the project
has no billing account). A hard cap (MAX_BYTES) stops any query that would read more than expected.

USAGE (use the project's Python environment, which has the BigQuery library):
  C:/scan-data/venv-matching/Scripts/python.exe pipeline/match_extract_bq.py --dry-run
  C:/scan-data/venv-matching/Scripts/python.exe pipeline/match_extract_bq.py            # runs it, writes the table
Needs: gcloud sign-in done once (`gcloud auth application-default login`) and BQ_PROJECT in .env.
"""
import argparse
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca   # reuses the .env reader

from google.cloud import bigquery

FIRST_MONTH, LAST_MONTH = "202401", "202610"     # window of archive months read
MAX_BYTES = 450 * 10**9                            # refuse to run anything bigger (about 450 GB)
DATASET, TABLE = "match", "repo_month"
LOCATION = "US"                                    # the GitHub Archive dataset lives in the US

SQL = f"""
SELECT
  repo.name AS repo_name,
  _TABLE_SUFFIX AS ym,
  COUNTIF(type = 'WatchEvent') AS n_stars,
  COUNTIF(type = 'ForkEvent') AS n_forks,
  COUNTIF(type = 'ReleaseEvent') AS n_releases,
  COUNTIF(type = 'PullRequestEvent') AS n_pulls,
  COUNTIF(type = 'IssuesEvent') AS n_issues,
  COUNTIF(type IN ('IssueCommentEvent', 'PullRequestReviewCommentEvent')) AS n_comments,
  COUNT(*) AS total_events,
  COUNT(DISTINCT actor.id) AS users_involved,
  MIN(created_at) AS first_event
FROM `githubarchive.month.*`
WHERE _TABLE_SUFFIX BETWEEN '{FIRST_MONTH}' AND '{LAST_MONTH}'
GROUP BY repo_name, ym
QUALIFY SUM(n_stars) OVER (PARTITION BY repo_name) >= 10
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="only report how many bytes it would read")
    a = ap.parse_args()
    ca.load_env()
    project = os.environ.get("BQ_PROJECT")
    if not project:
        sys.exit("BQ_PROJECT missing from .env")
    client = bigquery.Client(project=project, location=LOCATION)

    dry = client.query(SQL, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False))
    gb = dry.total_bytes_processed / 1e9
    print(f"dry run: the query would read {gb:.1f} GB (cap {MAX_BYTES / 1e9:.0f} GB; free allowance 1,100 GB a month)")
    if a.dry_run:
        return
    if dry.total_bytes_processed > MAX_BYTES:
        sys.exit("refusing to run: more than the cap")

    ds = bigquery.Dataset(f"{project}.{DATASET}")
    ds.location = LOCATION
    client.create_dataset(ds, exists_ok=True)
    dest = f"{project}.{DATASET}.{TABLE}"
    cfg = bigquery.QueryJobConfig(destination=dest, write_disposition="WRITE_TRUNCATE",
                                  maximum_bytes_billed=MAX_BYTES, use_query_cache=False)
    t0 = time.time()
    job = client.query(SQL, job_config=cfg)
    print(f"running job {job.job_id} ... (this can take several minutes)", flush=True)
    job.result()
    t = client.get_table(dest)
    print(f"done in {(time.time() - t0) / 60:.1f} min: {t.num_rows:,} repo-month rows, {t.num_bytes / 1e9:.2f} GB stored "
          f"(sandbox storage cap 10 GiB); bytes read: {job.total_bytes_processed / 1e9:.1f} GB")


if __name__ == "__main__":
    main()
