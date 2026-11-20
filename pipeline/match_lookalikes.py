#!/usr/bin/env python3
"""
Lookalike matching (step S3), following He et al. (MSR '26) and the authors' scripts/matching_complex.py.

For each adoption month: up to 10,000 random candidate repositories (>= 10 stars in the archive window, active that
month, not an adopter); for every adopter and candidate, the paper's covariates over the 6 months BEFORE the adoption
month plus one bucket for everything earlier: distinct users, stars, forks, releases, pull requests, issues, comments,
total events, and age. A logistic regression on the standardized covariates gives each repository a propensity score.
Each adopter then gets the 3 candidates with the closest score that share its primary language. A candidate may serve
several adopters (as in the paper: 1,380 controls for 806 adopters).

Changes from the paper (all to be stated in the report):
  1. ONE logistic regression fitted on all adoption months together, not one per month. With about 9 adopters a month,
     a 60-input model fitted per month would just memorise them. Matching is still done within each adoption month.
  2. A candidate must never have had a CLAUDE.md (the paper required never adopting Cursor). Checked on GitHub at the
     repository root, only for candidates that pass the language test.
  3. "At least 10 stars ever" is computed from the archive window (Jan 2024 onward). "Everything earlier" and age use
     events since Jan 2024 only, and the earlier bucket sums monthly distinct users instead of counting distinct users
     over the whole period.

Stages (each saves its work and can be rerun):
  adopters-bq  read the adopters' own monthly activity from BigQuery (no star filter), into match.adopter_month
  candidates   per adoption month, sample candidates and compute covariates in BigQuery; saved to data/raw/match/
  score        fit the model, write propensity scores
  match        choose 3 lookalikes per adopter (GitHub checks for language and CLAUDE.md)
  report       counts at every filter, balance table (like the paper's Table 5), summary files
  selftest     run score + match + report on made-up data (no network)
Run with the project's environment:  C:/scan-data/venv-matching/Scripts/python.exe pipeline/match_lookalikes.py --stage ...
Inputs: data/interim/count_sample_files.csv (from count_adopters.py; rows with eligible = 1); BQ_PROJECT in .env.
Outputs: data/interim/matches.csv, data/interim/match_controls.csv, results/match_summary.txt, results/match_balance.txt
"""
import argparse
import json
import os
import sys
import time
import warnings

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca   # token loading, retrying GitHub GET, simple JSON cache

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

ROOT = ca.ROOT
RAW = os.path.join(ROOT, "data", "raw", "match")
INTERIM, RESULTS = ca.INTERIM_DIR, ca.RESULTS_DIR
METRICS = ["users_involved", "n_stars", "n_forks", "n_releases", "n_pulls", "n_issues", "n_comments", "total_events"]
N_LAGS = 6
LOCATION = "US"


def ym_add(ym, k):
    t = int(ym[:4]) * 12 + (int(ym[4:]) - 1) + k
    return f"{t // 12:04d}{t % 12 + 1:02d}"


def feature_cols():
    return [f"{m}_l{i}" for m in METRICS for i in range(1, N_LAGS + 1)] + [f"{m}_sum" for m in METRICS]


# ----------------------------------------------------------------------------- adopters
def load_adopters(path):
    df = pd.read_csv(path)
    df = df[df["eligible"] == 1].copy()
    df["adoption_month"] = df["adopted"].astype(str).str[:7].str.replace("-", "", regex=False)
    df = df.sort_values("adopted").drop_duplicates("full_name")
    df["language"] = df["language"].where(df["language"].notna(), None)
    return df[["full_name", "language", "adopted", "adoption_month", "window"]].reset_index(drop=True)


# ----------------------------------------------------------------------------- BigQuery stages
def bq_client():
    from google.cloud import bigquery
    ca.load_env()
    project = os.environ.get("BQ_PROJECT")
    if not project:
        sys.exit("BQ_PROJECT missing from .env")
    return bigquery, bigquery.Client(project=project, location=LOCATION), project


def adopters_sql(first="202401", last="202610"):
    return f"""
SELECT repo.name AS repo_name, _TABLE_SUFFIX AS ym,
  COUNTIF(type = 'WatchEvent') AS n_stars, COUNTIF(type = 'ForkEvent') AS n_forks,
  COUNTIF(type = 'ReleaseEvent') AS n_releases, COUNTIF(type = 'PullRequestEvent') AS n_pulls,
  COUNTIF(type = 'IssuesEvent') AS n_issues,
  COUNTIF(type IN ('IssueCommentEvent', 'PullRequestReviewCommentEvent')) AS n_comments,
  COUNT(*) AS total_events, COUNT(DISTINCT actor.id) AS users_involved, MIN(created_at) AS first_event
FROM `githubarchive.month.*`
WHERE _TABLE_SUFFIX BETWEEN '{first}' AND '{last}' AND repo.name IN UNNEST(@repos)
GROUP BY repo_name, ym
"""


def features_sql(project, month, n_cand):
    lags = [ym_add(month, -i) for i in range(1, N_LAGS + 1)]
    agg = []
    for metric in METRICS:
        for i, ym in enumerate(lags, 1):
            agg.append(f"SUM(IF(r.ym = '{ym}', r.{metric}, 0)) AS {metric}_l{i}")
        agg.append(f"SUM(IF(r.ym < '{lags[-1]}', r.{metric}, 0)) AS {metric}_sum")
    agg_sql = ",\n    ".join(agg)
    rm, am = f"`{project}.match.repo_month`", f"`{project}.match.adopter_month`"
    return f"""
WITH cand AS (
  SELECT repo_name FROM {rm}
  WHERE ym = '{month}' AND repo_name NOT IN UNNEST(@all_adopters)
  GROUP BY repo_name
  ORDER BY FARM_FINGERPRINT(CONCAT(repo_name, '{month}'))
  LIMIT {n_cand}
),
c AS (
  SELECT p.repo_name AS repo_name, 0 AS treatment,
    {agg_sql},
    MIN(r.first_event) AS first_event
  FROM cand p LEFT JOIN {rm} r ON r.repo_name = p.repo_name AND r.ym < '{month}'
  GROUP BY p.repo_name
),
t AS (
  SELECT p AS repo_name, 1 AS treatment,
    {agg_sql},
    MIN(r.first_event) AS first_event
  FROM UNNEST(@adopters_m) AS p LEFT JOIN {am} r ON r.repo_name = p AND r.ym < '{month}'
  GROUP BY p
)
SELECT * FROM c UNION ALL SELECT * FROM t
"""


def stage_adopters_bq(adopters, dry):
    bigquery, client, project = bq_client()
    names = adopters["full_name"].tolist()
    params = [bigquery.ArrayQueryParameter("repos", "STRING", names)]
    sql = adopters_sql()
    d = client.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True, query_parameters=params, use_query_cache=False))
    print(f"adopters-bq: {len(names)} adopters; the query would read {d.total_bytes_processed / 1e9:.0f} GB")
    if dry:
        return
    client.create_dataset(bigquery.Dataset(f"{project}.match"), exists_ok=True)
    cfg = bigquery.QueryJobConfig(destination=f"{project}.match.adopter_month", write_disposition="WRITE_TRUNCATE",
                                  query_parameters=params, maximum_bytes_billed=450 * 10**9, use_query_cache=False)
    job = client.query(sql, job_config=cfg)
    job.result()
    print(f"  done: {client.get_table(f'{project}.match.adopter_month').num_rows:,} adopter-month rows; "
          f"read {job.total_bytes_processed / 1e9:.0f} GB")


def stage_candidates(adopters, n_cand, dry, max_gb):
    bigquery, client, project = bq_client()
    os.makedirs(RAW, exist_ok=True)
    all_names = adopters["full_name"].tolist()
    total_bytes = 0
    for month, grp in adopters.groupby("adoption_month"):
        out = os.path.join(RAW, f"features_{month}.parquet")
        if os.path.exists(out) and not dry:
            continue
        sql = features_sql(project, month, n_cand)
        params = [bigquery.ArrayQueryParameter("all_adopters", "STRING", all_names),
                  bigquery.ArrayQueryParameter("adopters_m", "STRING", grp["full_name"].tolist())]
        d = client.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True, query_parameters=params, use_query_cache=False))
        gb = d.total_bytes_processed / 1e9
        total_bytes += d.total_bytes_processed
        print(f"  month {month}: {len(grp)} adopters; reads {gb:.1f} GB", flush=True)
        if dry:
            continue
        if gb > max_gb:
            sys.exit(f"refusing: {gb:.1f} GB is over the per-month cap of {max_gb} GB")
        job = client.query(sql, job_config=bigquery.QueryJobConfig(query_parameters=params, maximum_bytes_billed=int(max_gb * 1e9),
                                                                 use_query_cache=False))
        df = job.result().to_dataframe()
        df["adoption_month"] = month
        df.to_parquet(out)
        print(f"    saved {len(df):,} rows ({int(df['treatment'].sum())} adopters)", flush=True)
    print(f"candidates: total read this stage {total_bytes / 1e9:.0f} GB (free allowance 1,100 GB a month)")


# ----------------------------------------------------------------------------- scoring
def load_features():
    import glob
    files = sorted(glob.glob(os.path.join(RAW, "features_*.parquet")))
    if not files:
        sys.exit("no feature files yet; run the candidates stage")
    return pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)


def add_age(df):
    """Age in days at the end of the month before adoption, from the first archive event (as in the paper)."""
    end = pd.to_datetime(df["adoption_month"] + "01") - pd.Timedelta(days=1)
    first = pd.to_datetime(df["first_event"]).dt.tz_localize(None)
    df["age_days"] = (end - first).dt.days.clip(lower=0).fillna(0)
    return df


def fit_scores(df):
    df = add_age(df.copy())
    cols = feature_cols() + ["age_days"]
    X = df[cols].fillna(0).astype(float).values
    y = df["treatment"].astype(int).values
    Xs = StandardScaler().fit_transform(X)
    model = LogisticRegression(random_state=42, max_iter=2000).fit(Xs, y)
    p = model.predict_proba(Xs)[:, 1]
    auc = roc_auc_score(y, p)
    ll_full = float(np.sum(y * np.log(p + 1e-12) + (1 - y) * np.log(1 - p + 1e-12)))
    q = y.mean()
    ll_null = float(np.sum(y * np.log(q) + (1 - y) * np.log(1 - q)))
    r2 = 1 - ll_full / ll_null
    df["propensity"] = p
    return df, auc, r2


def stage_score():
    df = load_features()
    n_t = int(df["treatment"].sum())
    print(f"score: {len(df):,} rows, {n_t} adopters, {len(df) - n_t:,} candidates")
    df, auc, r2 = fit_scores(df)
    print(f"  AUC {auc:.3f} (paper: 0.83 to 0.91); McFadden pseudo R-squared {r2:.3f}")
    os.makedirs(RAW, exist_ok=True)
    df.to_parquet(os.path.join(RAW, "scored.parquet"))
    return df


# ----------------------------------------------------------------------------- GitHub checks
class GitHubFacts:
    def __init__(self):
        ca.init_session()
        self.repos = ca.Cache("match_gh_repos.json")
        self.claude = ca.Cache("match_gh_claude.json")

    def facts(self, full):
        v = self.repos.get(full)
        if v is None:
            try:
                r = ca.get(f"{ca.API}/repos/{full}")
            except ca.requests.HTTPError as e:      # e.g. 403 on a repo GitHub has disabled or blocked: not usable
                r = None
                print(f"  {full}: unreadable ({e.response.status_code}); skipped as a lookalike", flush=True)
            time.sleep(ca.SLEEP_CORE)
            if r is None:
                v = {"exists": False}
            else:
                j = r.json()
                v = {"exists": True, "language": j.get("language"), "archived": j["archived"], "fork": j["fork"]}
            self.repos.put(full, v)
        return v

    def has_claude_md(self, full):
        v = self.claude.get(full)
        if v is None:
            try:
                r = ca.get(f"{ca.API}/repos/{full}/contents/CLAUDE.md")
                v = {"has": r is not None}
            except ca.requests.HTTPError as e:      # cannot check: treat as "has one" so it is skipped, never used
                v = {"has": True, "error": e.response.status_code}
            time.sleep(ca.SLEEP_CORE)
            self.claude.put(full, v)
        return v["has"]

    def save(self):
        self.repos.save()
        self.claude.save()


# ----------------------------------------------------------------------------- matching
def match_all(scored, adopters, gh, n_matches=3):
    """For each adopter: controls from the same adoption month, closest propensity first, same language, never CLAUDE.md."""
    rows, tally = [], {"adopters": 0, "scanned": 0, "missing": 0, "language_mismatch": 0, "has_claude_md": 0, "matched": 0}
    for _, a in adopters.iterrows():
        month = a["adoption_month"]
        pool = scored[(scored["adoption_month"] == month) & (scored["treatment"] == 0)]
        me = scored[(scored["adoption_month"] == month) & (scored["repo_name"] == a["full_name"])]
        if me.empty:
            continue
        tally["adopters"] += 1
        score = float(me["propensity"].iloc[0])
        order = pool.assign(diff=(pool["propensity"] - score).abs()).sort_values("diff")
        got, skipped = [], {"missing": 0, "lang": 0, "claude": 0}
        for _, c in order.iterrows():
            if len(got) >= n_matches:
                break
            tally["scanned"] += 1
            f = gh.facts(c["repo_name"])
            if not f["exists"]:
                skipped["missing"] += 1
                tally["missing"] += 1
                continue
            if a["language"] is not None and f.get("language") != a["language"]:
                skipped["lang"] += 1
                tally["language_mismatch"] += 1
                continue
            if gh.has_claude_md(c["repo_name"]):
                skipped["claude"] += 1
                tally["has_claude_md"] += 1
                continue
            got.append((c["repo_name"], float(c["propensity"])))
        tally["matched"] += len(got)
        row = {"adopter": a["full_name"], "adoption_month": month, "language": a["language"], "adopter_score": score,
               "n_matched": len(got), "skipped_missing": skipped["missing"], "skipped_language": skipped["lang"],
               "skipped_claude_md": skipped["claude"]}
        for i in range(n_matches):
            row[f"control_{i + 1}"] = got[i][0] if i < len(got) else ""
            row[f"control_{i + 1}_score"] = got[i][1] if i < len(got) else np.nan
        rows.append(row)
    return pd.DataFrame(rows), tally


def stage_match(adopters):
    scored = pd.read_parquet(os.path.join(RAW, "scored.parquet"))
    gh = GitHubFacts()
    try:
        matches, tally = match_all(scored, adopters, gh)
    finally:
        gh.save()
    os.makedirs(INTERIM, exist_ok=True)
    matches.to_csv(os.path.join(INTERIM, "matches.csv"), index=False)
    with open(os.path.join(RAW, "match_tally.json"), "w", encoding="utf-8") as f:
        json.dump(tally, f)
    print(f"match: {tally}")
    return matches, tally


# ----------------------------------------------------------------------------- report
def smd(a, b):
    sd = np.sqrt((a.var() + b.var()) / 2)
    return 0.0 if sd == 0 or np.isnan(sd) else float((a.mean() - b.mean()) / sd)


def balance_table(scored, matches):
    cols = feature_cols() + ["age_days"]
    treat = scored[scored["treatment"] == 1].set_index("repo_name")
    ctrl_all = scored[scored["treatment"] == 0]
    both = scored.set_index(["adoption_month", "repo_name"])
    matched_rows = []
    for _, m in matches.iterrows():
        for i in (1, 2, 3):
            c = m[f"control_{i}"]
            if isinstance(c, str) and c:
                matched_rows.append(both.loc[(m["adoption_month"], c)])
    ctrl_m = pd.DataFrame(matched_rows)
    t = treat.loc[treat.index.isin(matches["adopter"])]
    out = []
    for c in cols:
        out.append((c, smd(t[c].astype(float), ctrl_all[c].astype(float)),
                    smd(t[c].astype(float), ctrl_m[c].astype(float)) if len(ctrl_m) else np.nan))
    return pd.DataFrame(out, columns=["covariate", "smd_before", "smd_after"]), ctrl_m


def stage_report(adopters, matches, tally, auc=None, r2=None):
    scored = pd.read_parquet(os.path.join(RAW, "scored.parquet"))
    bal, ctrl_m = balance_table(scored, matches)
    L = ["LOOKALIKE MATCHING SUMMARY (generated by pipeline/match_lookalikes.py; do not edit by hand)",
         f"Adopters offered: {len(adopters)}; adopters with covariates: {tally['adopters']}",
         f"Candidates examined in score order: {tally['scanned']}",
         f"  skipped, repository no longer exists: {tally['missing']}",
         f"  skipped, different primary language:  {tally['language_mismatch']}",
         f"  skipped, has a CLAUDE.md:             {tally['has_claude_md']}",
         f"Lookalikes chosen: {tally['matched']} slots ({int((matches['n_matched'] == 3).sum())} adopters have all 3, "
         f"{int((matches['n_matched'] < 3).sum())} have fewer)"]
    uniq = pd.Series([c for i in (1, 2, 3) for c in matches[f"control_{i}"] if isinstance(c, str) and c]).nunique()
    L.append(f"Distinct lookalikes: {uniq} (reuse factor {tally['matched'] / max(uniq, 1):.2f}; the paper: 1,380 for 806 adopters)")
    if auc is not None:
        L.append(f"Scoring model: AUC {auc:.3f}, McFadden R2 {r2:.3f} (paper: AUC 0.83 to 0.91)")
    L += ["", "BALANCE (standardized mean difference between adopters and lookalikes; below 0.1 is good, above 0.25 is poor)",
          f"  mean |difference| before matching (adopters vs all candidates): {bal['smd_before'].abs().mean():.3f}",
          f"  mean |difference| after matching (adopters vs chosen lookalikes): {bal['smd_after'].abs().mean():.3f}",
          f"  covariates still above 0.25 after matching: {int((bal['smd_after'].abs() > 0.25).sum())} of {len(bal)}",
          "  largest remaining differences:"]
    for _, r in bal.reindex(bal["smd_after"].abs().sort_values(ascending=False).index).head(8).iterrows():
        L.append(f"    {r['covariate']:<22} before {r['smd_before']:+.2f}  after {r['smd_after']:+.2f}")
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "match_summary.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    bal.to_csv(os.path.join(INTERIM, "match_balance.csv"), index=False)
    pd.Series(sorted({c for i in (1, 2, 3) for c in matches[f"control_{i}"] if isinstance(c, str) and c}), name="control") \
        .to_csv(os.path.join(INTERIM, "match_controls.csv"), index=False)
    print("\n".join(L))


# ----------------------------------------------------------------------------- self test
def selftest():
    """Made-up data, no network: checks that scoring, matching, counts and the balance table run and behave."""
    rng = np.random.default_rng(1)
    rows, adopters = [], []
    langs = ["Python", "TypeScript", "Go"]
    for month in ["202506", "202507"]:
        for k in range(30):                      # adopters: busier than candidates
            name = f"adopter/{month}-{k}"
            adopters.append({"full_name": name, "language": langs[k % 3], "adopted": f"{month[:4]}-{month[4:]}-15",
                             "adoption_month": month, "window": "W1"})
            base = rng.gamma(3, 4)
            rows.append({"repo_name": name, "treatment": 1, "adoption_month": month, "first_event": pd.Timestamp("2024-02-01"),
                         **{c: rng.poisson(base) for c in feature_cols()}})
        for k in range(800):
            base = rng.gamma(2, 2)
            rows.append({"repo_name": f"cand/{month}-{k}", "treatment": 0, "adoption_month": month,
                         "first_event": pd.Timestamp("2024-03-01"), **{c: rng.poisson(base) for c in feature_cols()}})
    feats = pd.DataFrame(rows)
    adopters = pd.DataFrame(adopters)
    scored, auc, r2 = fit_scores(feats)
    assert 0.5 < auc <= 1.0, auc

    class FakeGH:                                  # languages cycle; every 7th candidate "has a CLAUDE.md"; every 11th is gone
        def facts(self, full):
            n = abs(hash(full)) % 997
            return {"exists": n % 11 != 0, "language": langs[n % 3], "archived": False, "fork": False}

        def has_claude_md(self, full):
            return abs(hash(full)) % 7 == 0

    matches, tally = match_all(scored, adopters, FakeGH())
    assert len(matches) == 60 and (matches["n_matched"] == 3).all(), matches["n_matched"].value_counts()
    for _, m in matches.iterrows():                # every control: same month, same language
        for i in (1, 2, 3):
            c = m[f"control_{i}"]
            assert c.startswith("cand/" + m["adoption_month"]), (m["adopter"], c)
            assert FakeGH().facts(c)["language"] == m["language"]
            assert not FakeGH().has_claude_md(c)
    scored_path = os.path.join(RAW, "scored.parquet")
    os.makedirs(RAW, exist_ok=True)
    scored.to_parquet(scored_path.replace("scored.parquet", "selftest_scored.parquet"))
    bal, _ = balance_table(scored, matches)
    assert bal["smd_after"].abs().mean() < bal["smd_before"].abs().mean(), "matching should improve balance"
    print(f"selftest OK: AUC {auc:.2f}; 60 adopters all got 3 lookalikes (same month, same language, no CLAUDE.md); "
          f"mean |difference| before {bal['smd_before'].abs().mean():.2f} -> after {bal['smd_after'].abs().mean():.2f}; {tally}")


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True,
                    choices=["adopters-bq", "candidates", "score", "match", "report", "selftest", "all-local"])
    ap.add_argument("--adopters", default=os.path.join(INTERIM, "count_sample_files.csv"))
    ap.add_argument("--n-candidates", type=int, default=10000)
    ap.add_argument("--max-gb", type=float, default=60, help="refuse a candidates query reading more than this per month")
    ap.add_argument("--dry-run", action="store_true", help="BigQuery stages: only report how many bytes would be read")
    a = ap.parse_args()
    if a.stage == "selftest":
        return selftest()
    adopters = load_adopters(a.adopters)
    print(f"adopters loaded: {len(adopters)} eligible, {adopters['adoption_month'].nunique()} adoption months")
    if a.stage == "adopters-bq":
        return stage_adopters_bq(adopters, a.dry_run)
    if a.stage == "candidates":
        return stage_candidates(adopters, a.n_candidates, a.dry_run, a.max_gb)
    if a.stage == "score":
        return stage_score()
    if a.stage == "match":
        return stage_match(adopters)
    if a.stage in ("report", "all-local"):
        df = load_features() if a.stage == "all-local" else None
        auc = r2 = None
        if a.stage == "all-local":
            scored = stage_score()
            _, auc, r2 = fit_scores(df)
        matches, tally = stage_match(adopters) if a.stage == "all-local" else (
            pd.read_csv(os.path.join(INTERIM, "matches.csv"), dtype={"adoption_month": str}).fillna(""), None)
        if tally is None:
            tp = os.path.join(RAW, "match_tally.json")
            if not os.path.exists(tp):
                sys.exit("run the match stage first (or --stage all-local)")
            with open(tp, encoding="utf-8") as f:
                tally = json.load(f)
        stage_report(adopters, matches, tally, auc, r2)


if __name__ == "__main__":
    main()
