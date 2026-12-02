#!/usr/bin/env python3
"""
One command for the whole analysis (steps S5, R1.2, R2.2, R3.4, R3.5):
  1. build the panel (build_panel.py)          2. RQ2 file sizes (rq2_sizes.py)
  3. RQ3 trailer check (rq3_trailers.py)        4. RQ1, RQ2, RQ3 estimates and verdicts as CSVs (r/run_analysis.R)
Results: results/analysis/ (summary.md and CSV files; see results/README.md) and results/panel_summary.txt.

  C:/scan-data/venv-matching/Scripts/python.exe pipeline/run_all_analysis.py          real data
  C:/scan-data/venv-matching/Scripts/python.exe pipeline/run_all_analysis.py --test   made-up data with planted effects
The --test run writes only to data/test/ and never touches study results.
Needs: the native R in C:/scan-data/tools/R-4.3.3 (pipeline/r/setup_r_windows.R) and the matching venv.
"""
import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RSCRIPT = r"C:\scan-data\tools\R-4.3.3\bin\Rscript.exe"
PY = sys.executable


def run(cmd):
    print("\n$ " + " ".join(cmd), flush=True)
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode != 0:
        sys.exit(f"step failed (exit {r.returncode}): {' '.join(cmd)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    r_script = os.path.join("pipeline", "r", "run_analysis.R")
    if a.test:
        t = os.path.join("data", "test")
        run([PY, "pipeline/make_test_panel.py", t])
        run([RSCRIPT, r_script, f"{t}/panel_monthly.csv", f"{t}/out", f"{t}/rq2_sizes.csv", f"{t}/matches.csv",
             f"{t}/rq2_llm_labels.csv", "results/cursor_months.csv", f"{t}/count_pass_summary.txt", f"{t}/lookalike_ai_tools.csv"])
        print(f"\nTest results: {t}/out/summary.md. Planted: warnings +0.25 (about +28%) for everyone; complexity +0.30 but "
              "0.15 lower for longer files and for W3; lines added +1.0 at month 0, +0.4 at month 1; a quarter of groups in Rust; "
              "3 adopters and 2 lookalikes with an unscanned month. Expected: RQ1 velocity holds, warnings and complexity hold; "
              "RQ2 and RQ3: large / W3 lower on complexity, warnings about equal, so 'supported' or 'leans supported'.")
        return
    run([PY, "pipeline/build_panel.py"])
    run([PY, "pipeline/rq2_sizes.py"])
    run([PY, "pipeline/rq3_trailers.py"])
    run([RSCRIPT, r_script, "data/interim/panel_monthly.csv", "results/analysis", "data/interim/rq2_sizes.csv", "data/interim/matches.csv",
         "data/interim/rq2_llm_labels.csv", "results/cursor_months.csv", "results/count_pass_summary_1900pages.txt",
         "data/interim/lookalike_ai_tools.csv"])
    print("\nDone: results/analysis/summary.md")


if __name__ == "__main__":
    main()
