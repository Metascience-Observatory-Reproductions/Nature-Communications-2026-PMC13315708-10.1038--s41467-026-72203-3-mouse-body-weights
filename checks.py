"""Consistency checks on the Fig. 5e body weights (Source Data sheet Fig5, rows 11-22).

Reads fig5e_body_weights.csv, fig5f_survival.csv, compare.csv (written by replay.py) and figure_points.csv
(written by extract_figure_points.py from the article PDF). Writes figure_comparison.csv.
Imports the recipe table from replay.py; no other generator code.
"""

import csv
from collections import Counter
from pathlib import Path

import numpy as np

from replay import DIFFER, NOT_GENERATED, RECIPES, block

HERE = Path(__file__).resolve().parent
TOL_G = 0.02          # plotted vs file, in grams (the PDF places marks on a 0.0125 g grid)

table = list(csv.DictReader(open(HERE / "fig5e_body_weights.csv", newline="")))
compare = list(csv.DictReader(open(HERE / "compare.csv", newline="")))
plotted = {(r["group"], int(r["day"])): r
           for r in csv.DictReader(open(HERE / "figure_points.csv", newline=""))}
NAMES = list(table[0])[1:]


def column(name):
    return np.array([float(r[name]) for r in table if r[name] != ""])


n_obs = 0


def obs(title):
    global n_obs
    n_obs += 1
    print(f"\n{n_obs}. {title}")


# 1 -------------------------------------------------------------------------------------
obs("Which draws each generated column uses")
by_draws = Counter()
for col, name, seed, first, n, ddof, mean, sd, dec, order in RECIPES:
    by_draws[(seed, first, n)] += 1
for (seed, first, n), k in sorted(by_draws.items()):
    print(f"   seed {seed}, draws {first}-{first + n - 1}: {k} column(s)")
print(f"   {len(RECIPES)} of 40 columns are generated; the other 3 hold 3 values each "
      f"({', '.join(c for c, _ in NOT_GENERATED)}).")
print("   Only Control 3day to 18day share one stream; every other column starts a fresh "
      "stream, so most columns are the same draws, rescaled.")

# 2 -------------------------------------------------------------------------------------
obs("Each generated column has exactly the mean and SD of its constants")
n_mean = n_sd = 0
for col, name, seed, first, n, ddof, mean, sd, dec, order in RECIPES:
    v = np.array([float(round(x, dec)) for x in block(seed, first, n, ddof, mean, sd)])
    n_mean += abs(v.mean() - mean) < 0.005
    n_sd += abs(v.std(ddof=ddof) - sd) < 0.005
print(f"   before any cell differs, {n_mean} of {len(RECIPES)} generated columns have a mean "
      f"within 0.005 g of the constant and {n_sd} of {len(RECIPES)} an SD (with the column's "
      "ddof) within 0.005 g.")
dd = Counter(r[5] for r in RECIPES)
print(f"   SD with ddof 0 (np.std default): {dd[0]} columns; ddof 1: {dd[1]} columns. "
      "Columns using seed 123 all fit ddof 0.")
print("   Two constants are not 2-decimal: CD34/LNP 3day (column R) needs mean 13.409; "
      "column T is kept to 8 decimals.")

# 3 -------------------------------------------------------------------------------------
obs("Number of mice per column, against the caption's n = 3")
sizes = Counter(len(column(n)) for n in NAMES)
print("   values per column: " + ", ".join(f"{k} columns with {s}" for s, k in
                                          sorted(sizes.items(), reverse=True)))
print("   Fig. 5 caption: 'Data in ( e ) are from n = 3 biologically independent samples.'")
short = [(c, name, n) for c, name, s, f, n, *_ in RECIPES if n < 12]
for c, name, n in short:
    # standardising 12 draws and keeping the first n does not give the published column
    rec = next(r for r in RECIPES if r[0] == c)
    seed, first, _, ddof, mean, sd, dec = rec[2:9]
    alt = np.round(block(seed, first, 12, ddof, mean, sd)[:n], dec)
    pub = column(name)
    print(f"   {name} ({c}): {n} values, standardised over its own {n} draws; standardising "
          f"12 draws and keeping {n} matches {int(np.sum(np.abs(alt - pub) < 1e-9))} of {n}")

# 4 -------------------------------------------------------------------------------------
obs("Equal values in the same column")
dups = 0
cols_with = 0
for name in NAMES:
    c = Counter(column(name).tolist())
    extra = sum(k - 1 for k in c.values() if k > 1)
    dups += extra
    cols_with += extra > 0
z = np.random.RandomState(42).standard_normal(12)
print(f"   {dups} repeated values in {cols_with} of 40 columns. Seed 42 draws 4 and 5 are "
      f"{z[4]:.6f} and {z[5]:.6f}, so sheet rows 15 and 16 print the same weight in most "
      "seed-42 columns.")

# 5 -------------------------------------------------------------------------------------
obs("Cells of generated columns that differ from the generated value")
rows = [r for r in compare if r["cell"] in DIFFER]
ends0 = 0
for r in rows:
    g2 = round(float(r["generated"]), 2)
    pub = float(r["published"])
    ends0 += f"{g2:.2f}".endswith("0")
    print(f"   {r['cell']:5s} {r['group']} {r['day']}: published {pub:.2f}, generated "
          f"{g2:.2f}, difference {pub - g2:+.2f}")
same2 = [r for r in compare if r["generated"] and r["cell"] not in DIFFER
         and r["cell"].rstrip("0123456789") != "T"]
base0 = sum(f"{round(float(r['generated']), 2):.2f}".endswith("0") for r in same2)
d = [float(r["published"]) - round(float(r["generated"]), 2) for r in rows]
print(f"   {len(rows)} cells; {ends0} of them have a generated value whose second decimal "
      f"is 0, against {base0} of {len(same2)} reproduced 2-decimal cells. The differences "
      f"are {min(abs(x) for x in d):.2f} to {max(abs(x) for x in d):.2f} g; "
      f"{sum(x > 0 for x in d)} of {len(d)} are upward.")

# 6 -------------------------------------------------------------------------------------
obs("Row order of Control 3day to 15day (columns B-F)")
for col, name, seed, first, n, ddof, mean, sd, dec, order in RECIPES:
    if order is None:
        continue
    moved = sum(k != i for i, k in enumerate(order))
    print(f"   {name} ({col}): draws {first}-{first + n - 1}, {moved} of 12 rows hold another "
          f"row's draw; published row order = draw order {order}")
print("   Control 3day is the draw order with rows 14<->17 and 16<->22 exchanged.")

# 7 -------------------------------------------------------------------------------------
obs("Fig. 5e: plotted mean and SD against the file and against the constants")
out = []
groups = ["Control", "Saline", "CD34/LNP", "CD34/LNP-VEGFA mRNA", "CD34/LNP-CAR mRNA"]
recipe_by_name = {r[1]: r for r in RECIPES}
counts = Counter()
for g in groups:
    for day in range(0, 22, 3):
        name = f"{g} {day}day"
        v = column(name)
        p = plotted[(g, day)]
        pm, ps = float(p["plotted_mean_g"]), float(p["plotted_sd_g"])
        fm, fs = v.mean(), v.std(ddof=1)
        rec = recipe_by_name.get(name)
        cm, cs = (rec[6], rec[7]) if rec else (None, None)
        row = {"panel": "5e", "group": g, "day": day, "n_file": len(v),
               "plotted_mean": f"{pm:.3f}", "file_mean": f"{fm:.3f}",
               "constant_mean": "" if cm is None else cm,
               "plotted_sd": f"{ps:.3f}", "file_sd": f"{fs:.3f}",
               "constant_sd": "" if cs is None else cs}
        out.append(row)
        counts["points"] += 1
        counts["file_mean"] += abs(pm - fm) <= TOL_G
        counts["file_sd"] += abs(ps - fs) <= TOL_G
        counts["file_both"] += abs(pm - fm) <= TOL_G and abs(ps - fs) <= TOL_G
        if rec:
            counts["gen"] += 1
            counts["const_mean"] += abs(pm - cm) <= TOL_G
            counts["const_sd"] += abs(ps - cs) <= TOL_G
            counts["const_both"] += abs(pm - cm) <= TOL_G and abs(ps - cs) <= TOL_G
with open(HERE / "figure_comparison.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)
print(f"   {counts['points']} plotted group means with error bars (5 groups x 8 days).")
print(f"   file mean +- SD (ddof 1, 'mean +- s.d.' per the caption) within +-{TOL_G} g of "
      f"the plotted mean and bar: means {counts['file_mean']}, SDs {counts['file_sd']}, "
      f"both {counts['file_both']} of {counts['points']}")
print(f"   generator constants within +-{TOL_G} g: means {counts['const_mean']}, SDs "
      f"{counts['const_sd']}, both {counts['const_both']} of {counts['gen']} generated columns")
worst = max(out, key=lambda r: abs(float(r["plotted_mean"]) - float(r["file_mean"])))
print(f"   largest mean difference: {worst['group']} day {worst['day']}, plotted "
      f"{worst['plotted_mean']} g, file {worst['file_mean']} g (n = {worst['n_file']})")
print("   -> figure_comparison.csv")

# 8 -------------------------------------------------------------------------------------
obs("The three day-21 columns with 3 values")
for c, name in NOT_GENERATED:
    v = column(name)
    g, day = name.rsplit(" ", 1)
    p = plotted[(g, int(day[:-3]))]
    print(f"   {name} ({c}): {v.tolist()}, mean {v.mean():.3f}, SD {v.std(ddof=1):.3f}; "
          f"plotted {float(p['plotted_mean_g']):.3f} +- {float(p['plotted_sd_g']):.3f}")

# 9 -------------------------------------------------------------------------------------
obs("Body-weight column sizes against the Fig. 5f survival sheet (same Source Data sheet)")
surv = list(csv.DictReader(open(HERE / "fig5f_survival.csv", newline="")))
print("   fig5f_survival.csv: one row per mouse, 'Time/days' and a 0/1 code per group. "
      "Read here as Prism's\n   event code (1 = died on that day, 0 = alive at day 21); "
      "the header says '0: death; 1: alive'.")
for g in groups:
    key = next(k for k in surv[0] if k.startswith(g + "("))
    recs = [(int(r["Time/days"]), int(r[key])) for r in surv if r[key] != ""]
    parts = []
    for day in (15, 18, 21):
        before = len(recs) - sum(1 for t, e in recs if e == 1 and t < day)
        upto = len(recs) - sum(1 for t, e in recs if e == 1 and t <= day)
        parts.append(f"day {day}: {len(column(f'{g} {day}day'))} weights, "
                     f"{before} alive before / {upto} after that day")
    print(f"   {g} ({len(recs)} mice, {sum(e for _, e in recs)} coded 1): " + "; ".join(parts))

print(f"\n{n_obs} observations.")
