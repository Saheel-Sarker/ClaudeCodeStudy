"""Write the figure data into report.tex from results/analysis/ (re-run after any new analysis output).

The figures are drawn by pgfplots inside report.tex. This script only copies numbers: it reads the analysis CSVs and
writes one inline pgfplots table per series between the FIGDATA markers in report.tex, so Overleaf needs one file.
Columns in every table: x (position on the x-axis), pct (effect in percent), ep and em (distance to the upper and
lower end of the 95% range, for the error bars).

Run from the repository root:  python report/make_figdata.py
"""
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results" / "analysis"
TEX = ROOT / "report" / "report.tex"

OUTCOMES = {  # CSV outcome name -> name used in the TeX macros
    "commits": "Commits",
    "lines_added": "Lines",
    "quality_warnings": "Warnings",
    "cognitive_complexity": "Complexity",
    "duplicated_lines_density": "Duplication",
    "golf": "Golf",
}
SHIFT = {"claude_code": ("CC", -0.12), "cursor_reestimated": ("Cu", 0.12)}  # side by side, not on top
RQ2_GROUPS = ["small", "medium", "large"]
RQ3_GROUPS = ["W1", "W2", "W3"]


def read(name):
    with open(RES / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def table(macro, rows):
    """rows: list of (x, pct, lo, hi). Returns one \\pgfplotstableread line."""
    body = r"x pct ep em\\ " + " ".join(
        f"{x:g} {pct:.2f} {hi - pct:.2f} {pct - lo:.2f}\\\\" for x, pct, lo, hi in rows
    )
    return f"\\pgfplotstableread[row sep=\\\\]{{{body}}}\\{macro}"


def num(r, k):
    return float(r[k])


def main():
    out, counts = [], {}

    # Figure 1: monthly effects, Claude Code and Cursor re-estimated (dated note 12), months -6..3.
    for o, oname in OUTCOMES.items():
        if o == "golf":
            continue
        for study, (sname, dx) in SHIFT.items():
            rows = [r for r in read("rq1_months.csv") if r["outcome"] == o and r["study"] == study]
            rows.sort(key=lambda r: int(r["horizon"]))
            data = [(int(r["horizon"]) + dx, num(r, "pct"), num(r, "pct_lo"), num(r, "pct_hi")) for r in rows]
            macro = f"figOne{oname}{sname}"
            out.append(table(macro, data))
            counts[macro] = len(data)

    # Figures 2 and 3: one dot per group, main analysis only.
    for fname, macro_prefix, groups in [("rq2_groups.csv", "figTwo", RQ2_GROUPS), ("rq3_groups.csv", "figThree", RQ3_GROUPS)]:
        rows = [r for r in read(fname) if r["check"] == "main" and r["group"] in groups]
        for o in ["quality_warnings", "cognitive_complexity", "golf"]:
            sel = {r["group"]: r for r in rows if r["outcome"] == o}
            assert set(sel) == set(groups), (fname, o, sorted(sel))
            data = [(i + 1, num(sel[g], "pct"), num(sel[g], "pct_lo"), num(sel[g], "pct_hi")) for i, g in enumerate(groups)]
            macro = f"{macro_prefix}{OUTCOMES[o]}"
            out.append(table(macro, data))
            counts[macro] = len(data)

    text = TEX.read_text(encoding="utf-8")
    pattern = re.compile(r"(% BEGIN FIGDATA[^\n]*\n).*?(% END FIGDATA)", re.S)
    assert pattern.search(text), "FIGDATA markers not found in report.tex"
    text = pattern.sub(lambda m: m.group(1) + "\n".join(out) + "\n" + m.group(2), text)
    TEX.write_text(text, encoding="utf-8", newline="\n")

    for macro, n in counts.items():
        print(f"{macro}: {n} rows")
    print(f"wrote {len(counts)} tables into {TEX.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
