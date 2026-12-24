"""Regenerate the Fig. 5e body weights of the Source Data workbook with NumPy and compare
every cell with the published value.

Each column of sheet `Fig5`, rows 11-22, is n standard normal draws from
np.random.RandomState(seed), standardised to mean 0 and SD 1 (np.std with ddof 0 or 1),
then scaled to a two-decimal mean and SD and rounded to 2 decimals (8 for one column).

Reads fig5e_body_weights.csv (the transcription), writes compare.csv, prints a summary and
exits non-zero if any cell counted as reproduced differs from its published value.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# column letter, column name in the sheet, seed, first draw, n drawn, ddof, mean, SD, decimals,
# row order (published row i holds draw order[i] of the block; None = the draws in order)
RECIPES = [
    ("A", "Control 0day", 42, 0, 12, 0, 13.99, 0.54, 2, None),
    ("B", "Control 3day", 42, 0, 12, 0, 14.25, 0.67, 2, [0, 1, 2, 6, 4, 11, 3, 7, 8, 9, 10, 5]),
    ("C", "Control 6day", 42, 12, 12, 0, 14.73, 0.65, 2, [0, 7, 4, 8, 10, 2, 5, 6, 1, 3, 11, 9]),
    ("D", "Control 9day", 42, 24, 12, 0, 17.15, 1.10, 2, [3, 4, 1, 10, 2, 6, 0, 5, 7, 8, 9, 11]),
    ("E", "Control 12day", 42, 36, 12, 0, 18.11, 1.23, 2, [0, 9, 5, 4, 8, 10, 7, 6, 11, 3, 2, 1]),
    ("F", "Control 15day", 42, 48, 12, 0, 19.15, 1.64, 2, [7, 11, 2, 6, 4, 3, 9, 10, 5, 0, 8, 1]),
    ("G", "Control 18day", 42, 60, 12, 0, 20.00, 1.54, 2, None),
    ("H", "Control 21day", 42, 0, 12, 0, 22.54, 1.62, 2, None),
    ("I", "Saline 0day", 42, 0, 12, 1, 14.08, 0.52, 2, None),
    ("J", "Saline 3day", 42, 0, 12, 0, 13.99, 0.71, 2, None),
    ("K", "Saline 6day", 42, 0, 12, 0, 13.74, 0.68, 2, None),
    ("L", "Saline 9day", 42, 0, 12, 1, 13.71, 0.88, 2, None),
    ("M", "Saline 12day", 42, 0, 12, 0, 14.23, 0.67, 2, None),
    ("N", "Saline 15day", 42, 0, 12, 1, 14.31, 0.73, 2, None),
    ("O", "Saline 18day", 42, 0, 9, 0, 14.42, 0.91, 2, None),
    ("Q", "CD34/LNP 0day", 42, 0, 12, 1, 13.87, 0.66, 2, None),
    ("R", "CD34/LNP 3day", 42, 0, 12, 0, 13.409, 0.75, 2, None),
    ("S", "CD34/LNP 6day", 42, 0, 12, 1, 13.55, 0.68, 2, None),
    ("T", "CD34/LNP 9day", 123, 0, 12, 0, 13.51, 0.48, 8, None),
    ("U", "CD34/LNP 12day", 42, 0, 12, 1, 14.11, 0.67, 2, None),
    ("V", "CD34/LNP 15day", 42, 0, 12, 1, 14.58, 0.59, 2, None),
    ("W", "CD34/LNP 18day", 42, 0, 8, 1, 14.55, 0.64, 2, None),
    ("Y", "CD34/LNP-VEGFA mRNA 0day", 42, 0, 12, 1, 13.65, 0.58, 2, None),
    ("Z", "CD34/LNP-VEGFA mRNA 3day", 42, 0, 12, 0, 13.53, 0.55, 2, None),
    ("AA", "CD34/LNP-VEGFA mRNA 6day", 42, 0, 12, 1, 13.88, 0.62, 2, None),
    ("AB", "CD34/LNP-VEGFA mRNA 9day", 42, 0, 12, 0, 14.07, 0.67, 2, None),
    ("AC", "CD34/LNP-VEGFA mRNA 12day", 42, 0, 12, 1, 14.25, 0.66, 2, None),
    ("AD", "CD34/LNP-VEGFA mRNA 15day", 123, 0, 12, 0, 14.68, 0.64, 2, None),
    ("AE", "CD34/LNP-VEGFA mRNA 18day", 42, 0, 8, 1, 14.81, 0.87, 2, None),
    ("AG", "CD34/LNP-CAR mRNA 0day", 123, 0, 12, 0, 14.11, 0.64, 2, None),
    ("AH", "CD34/LNP-CAR mRNA 3day", 42, 0, 12, 1, 13.57, 0.38, 2, None),
    ("AI", "CD34/LNP-CAR mRNA 6day", 123, 0, 12, 0, 13.67, 0.68, 2, None),
    ("AJ", "CD34/LNP-CAR mRNA 9day", 42, 0, 12, 1, 15.75, 0.88, 2, None),
    ("AK", "CD34/LNP-CAR mRNA 12day", 123, 0, 12, 0, 17.26, 1.11, 2, None),
    ("AL", "CD34/LNP-CAR mRNA 15day", 42, 0, 12, 1, 17.97, 1.21, 2, None),
    ("AM", "CD34/LNP-CAR mRNA 18day", 123, 0, 12, 0, 19.84, 1.54, 2, None),
    ("AN", "CD34/LNP-CAR mRNA 21day", 42, 0, 10, 1, 20.56, 1.65, 2, None),
]
# columns with only 3 values each; no generated values
NOT_GENERATED = [("P", "Saline 21day"), ("X", "CD34/LNP 21day"),
                 ("AF", "CD34/LNP-VEGFA mRNA 21day")]
FIRST_ROW = 11          # sheet row of the first mouse
# cells of generated columns whose published value differs from the generated one
# (listed under "Not explained" in the README); every other cell must reproduce
DIFFER = {"E21", "F12", "L20", "Q12", "Q15", "R14", "V17", "Z13", "AB13", "AB20",
          "AD13", "AD18", "AN15", "AN16"}


def block(seed, first, n, ddof, mean, sd):
    """n draws starting at stream position `first`, standardised and scaled (unrounded)."""
    rs = np.random.RandomState(seed)
    z = rs.standard_normal(first + n)[first:]
    z = (z - z.mean()) / z.std(ddof=ddof)
    return mean + sd * z


def fmt_diff(d):
    return "0" if d == 0 else f"{d:.2e}"


def main():
    with open(HERE / "fig5e_body_weights.csv", newline="") as f:
        table = list(csv.DictReader(f))

    out = []
    n_inplace = n_reordered = n_differ = n_not_gen = n_fail = 0
    per_seed = {}
    for col, name, seed, first, n, ddof, mean, sd, dec, order in RECIPES:
        gen = block(seed, first, n, ddof, mean, sd)
        group, day = name.rsplit(" ", 1)
        for i in range(n):
            pub_text = table[i][name]
            pub = float(pub_text)
            k = i if order is None else order[i]
            g = float(gen[k])
            same = abs(round(g, dec) - pub) < 1e-9
            cell = f"{col}{FIRST_ROW + i}"
            if same == (cell in DIFFER):
                print(f"{cell}: published {pub_text}, generated {round(g, dec)}, "
                      f"{'expected to differ' if same else 'expected to reproduce'}")
                n_fail += 1
            if same and k == i:
                n_inplace += 1
            elif same:
                n_reordered += 1
            else:
                n_differ += 1
            if same:
                per_seed[seed] = per_seed.get(seed, 0) + 1
            out.append({
                "cell": cell, "sheet_row": FIRST_ROW + i,
                "group": group, "day": day, "seed": seed, "draw": first + k,
                "published": pub_text, "generated": repr(g),
                "diff": fmt_diff(pub - g),
            })
        # cells below the block must be empty
        for i in range(n, 12):
            if table[i][name] != "":
                print(f"unexpected value in {col}{FIRST_ROW + i}")
                n_fail += 1
    for col, name in NOT_GENERATED:
        group, day = name.rsplit(" ", 1)
        for i in range(12):
            if table[i][name] != "":
                n_not_gen += 1
                out.append({"cell": f"{col}{FIRST_ROW + i}", "sheet_row": FIRST_ROW + i,
                            "group": group, "day": day, "seed": "", "draw": "",
                            "published": table[i][name], "generated": "", "diff": ""})

    out.sort(key=lambda r: (len(r["cell"].rstrip("0123456789")), r["cell"].rstrip("0123456789"),
                            r["sheet_row"]))
    with open(HERE / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    total = n_inplace + n_reordered + n_differ + n_not_gen
    reproduced = n_inplace + n_reordered
    print("Fig. 5e body weights, Source Data sheet Fig5, rows 11-22 "
          f"({total} values in 40 columns)")
    print(f"  reproduced in their published row:            {n_inplace}")
    print(f"  reproduced, published in another row order:   {n_reordered}"
          "   (columns B-F)")
    print(f"  in a generated column but differing from it:  {n_differ}"
          "   (listed in compare.csv)")
    print(f"  in the three 3-value columns P, X, AF:        {n_not_gen}"
          "    (no generated values)")
    for seed in sorted(per_seed):
        print(f"  reproduced from seed {seed}: {per_seed[seed]}")
    print()
    print(f"{reproduced} of {reproduced} cells claimed as reproduced equal "
          "np.random.RandomState(42 or 123) standard normals, standardised and rescaled.")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
