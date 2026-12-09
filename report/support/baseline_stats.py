"""Typical adopter activity in the six months before adoption (descriptive baseline for the report).
Reads data/interim/panel_monthly.csv; writes nothing. Run: python -I report/support/baseline_stats.py"""
import csv, statistics as st
rows = list(csv.DictReader(open('data/interim/panel_monthly.csv', encoding='utf8')))
def rel(t, e):
    (y, m), (y2, m2) = map(int, t.split('-')), map(int, e.split('-'))
    return (y - y2) * 12 + (m - m2)
ad = [r for r in rows if r['role'] == 'adopter']
# keep only adopters with all 11 months (-6..+4), as in the analysis sample
by = {}
for r in ad: by.setdefault(r['repo_name'], set()).add(rel(r['time'], r['event']))
full = {k for k, v in by.items() if set(range(-6, 5)) <= v}
pre = [r for r in ad if r['repo_name'] in full and -6 <= rel(r['time'], r['event']) <= -1]
print('adopters with all months:', len(full), 'adopter-months before adoption:', len(pre))
for c in ('commits', 'lines_added'):
    v = [float(r[c]) for r in pre if r[c] != '']
    print(c, 'median', st.median(v), 'mean', round(st.mean(v)))
