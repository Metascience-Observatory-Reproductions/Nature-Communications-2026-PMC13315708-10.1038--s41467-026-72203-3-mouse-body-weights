"""Print the README's two tables from compare.csv and replay.py's recipe table:
"Published vs generated values" (five columns, all rows) and "Blocks by seed"."""

import csv
from pathlib import Path

from replay import DIFFER, RECIPES

HERE = Path(__file__).resolve().parent
compare = list(csv.DictReader(open(HERE / "compare.csv", newline="")))


def merged(ranges):
    out = []
    for a, b in sorted(ranges):
        if out and a <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return ", ".join(f"{a}-{b}" for a, b in out)


SHOW = [("A", "Control 0day"), ("G", "Control 18day"), ("J", "Saline 3day"),
        ("T", "CD34/LNP 9day"), ("AM", "CD34/LNP-CAR mRNA 18day")]
DEC = {"T": 8}
by_cell = {c["cell"]: c for c in compare}
print("<table>")
print("<tr><th rowspan=\"2\">sheet row</th>"
      + "".join(f"<th colspan=\"2\">{name} ({col})</th>" for col, name in SHOW) + "</tr>")
print("<tr>" + "<th>published</th><th>generated</th>" * len(SHOW) + "</tr>")
for row in range(11, 23):
    cells = []
    for col, name in SHOW:
        c = by_cell[f"{col}{row}"]
        d = DEC.get(col, 2)
        cells.append(f"<td>{c['published']}</td><td>{float(c['generated']):.{d}f}</td>")
    print(f"<tr><td>{row}</td>" + "".join(cells) + "</tr>")
print("</table>")
print()

print("| seed | generator | blocks (columns) | cells reproduced | draws used | where (sheet Fig5, rows 11-22) |")
print("|---|---|---|---|---|---|")
tot_b = tot_c = 0
for seed in (42, 123):
    recs = [r for r in RECIPES if r[2] == seed]
    cols = [r[0] for r in recs]
    cells = sum(1 for c in compare if c["seed"] == str(seed) and c["cell"] not in DIFFER)
    draws = merged([(r[3], r[3] + r[4] - 1) for r in recs])
    tot_b += len(recs)
    tot_c += cells
    print(f"| {seed} | NumPy `RandomState`, `standard_normal` | {len(recs)} | {cells} | {draws} "
          f"| columns {', '.join(cols)} |")
print(f"| total | | {tot_b} | {tot_c} | | |")
