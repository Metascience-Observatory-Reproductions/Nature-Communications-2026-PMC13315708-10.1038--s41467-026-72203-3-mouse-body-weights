# Reproducing data in "CAR-CD34 (+) hematopoietic stem/progenitor cells produced in vivo protect against thoracic aortic aneurysm and dissection" with a random number generator

**Summary**

- The Source Data workbook gives the per-mouse body weights behind Fig. 5e (sheet `Fig5`, rows 11–22: 5 groups × 8 days, 440 values). 417 of them equal NumPy standard normal draws from `np.random.RandomState(42)` or `RandomState(123)`, standardised to mean 0 and SD 1 and rescaled to a mean and SD given to two decimals.
- 37 of the 40 columns are made this way. 22 columns hold the same 12 seed-42 draws (draws 0–11), rescaled to different means and SDs. 372 cells reproduce in their published row; 45 Control cells (days 3–15) reproduce in another row order. 14 cells differ from the generated value by 0.01–0.23 g, and the three day-21 columns with 3 values are not generated.
- The paper presents the panel as measured "Body weight changes during model induction" (Fig. 5 caption), with "mice in the saline, CD34/LNP, and CD34/LNP-VEGFA mRNA groups exhibited a significant reduction in body weight compared with the control group" (Results). It does not say any values were simulated.
- The 40 means and error bars plotted in Fig. 5e equal the generator's mean and SD constants: 37 of 37 within ±0.02 g. The file's own mean ± SD agree for 17 of 40.

## Paper

Kaiwen Zhao, Yuzhen He, Renqi Yao, Shuangshuang Li, Lingxu Kong, Jinzhu Niu, Zan Zeng, Pengcheng Du, Hongqiao Zhu, Rong Zhao, Taiping Liang, Zaiping Jing and Jian Zhou, "CAR-CD34 (+) hematopoietic stem/progenitor cells produced in vivo protect against thoracic aortic aneurysm and dissection", *Nature Communications* 17, article 5648 (2026). DOI: [10.1038/s41467-026-72203-3](https://doi.org/10.1038/s41467-026-72203-3). Europe PMC: [PMC13315708](https://europepmc.org/article/PMC/PMC13315708).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at https://doi.org/10.1038/s41467-026-72203-3 and download the Source Data file `41467_2026_72203_MOESM4_ESM.xlsx` (Supplementary information). The same file is in the PMC Open Access copy: https://pmc-oa-opendata.s3.amazonaws.com/PMC13315708.1/41467_2026_72203_MOESM4_ESM.xlsx. Open sheet `Fig5`. The block headed "Figure 5e" has group names in row 9, days (`0day` … `21day`) in row 10 and one mouse per row in rows 11–22, cells A11:AN22. `fig5e_body_weights.csv` in this repository transcribes those cells with the sheet's column names; `fig5f_survival.csv` transcribes the "Figure 5f" survival block below it (A26:F86).
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13315708-10.1038--s41467-026-72203-3-mouse-body-weights.git
   cd Nature-Communications-2026-PMC13315708-10.1038--s41467-026-72203-3-mouse-body-weights
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`standard_normal`), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
Fig. 5e body weights, Source Data sheet Fig5, rows 11-22 (440 values in 40 columns)
  reproduced in their published row:            372
  reproduced, published in another row order:   45   (columns B-F)
  in a generated column but differing from it:  14   (listed in compare.csv)
  in the three 3-value columns P, X, AF:        9    (no generated values)
  reproduced from seed 42: 347
  reproduced from seed 123: 70

417 of 417 cells claimed as reproduced equal np.random.RandomState(42 or 123) standard normals, standardised and rescaled.
   ```
   Success means the last line reads `417 of 417 cells claimed as reproduced ...` and the exit status is 0. It writes `compare.csv`, with the published value, the generated value (unrounded) and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste this into a Python session that has NumPy:
   ```python
   import numpy as np
   rs = np.random.RandomState(42)
   z = rs.standard_normal(12)
   z = (z - z.mean()) / z.std()          # standardised, ddof 0
   print(np.round(13.99 + 0.54 * z, 2)[:4])   # Control 0day, cells A11-A14
   print(np.round(13.99 + 0.71 * z, 2)[:4])   # Saline 3day, cells J11-J14
   ```
   It prints `[14.14 13.66 14.26 14.92]` and `[14.19 13.56 14.34 15.21]`. These are sheet `Fig5` cells A11, A12, A13, A14 (Control 0day: 14.14, 13.66, 14.26, 14.92) and J11, J12, J13, J14 (Saline 3day: 14.19, 13.56, 14.34, 15.21).

## Dataset

Fig. 5e is a line plot of body weight (g) against time after initial model induction (days) for five groups, with a marker and error bar at days 0, 3, …, 21. The Source Data sheet gives one value per mouse.

- Fig. 5 caption: "e Body weight changes during model induction. Data in ( e ) are from n = 3 biologically independent samples." "All data are presented as mean ± s.d." and "Statistical significance and P -values of ( c , e , and h ) were analyzed by using two-way ANOVA followed by Tukey’s multiple comparisons test (two-sided)." and "Source data are provided as a Source Data file."
- Methods, "Animal models": mice "were simultaneously treated with saline, CD34/LNP (10 μg), CD34/LNP-VEGFA mRNA (10 μg), or CD34/LNP-CAR mRNA (10 μg) via intravenous injection through the tail vein ( n = 12 per group), with mice without BAPN inducement as the control group."
- Results: "As depicted in Fig. 5e , mice in the saline, CD34/LNP, and CD34/LNP-VEGFA mRNA groups exhibited a significant reduction in body weight compared with the control group. Conversely, administration of CD34/LNP-CAR mRNA significantly mitigated the weight inhibition effects of the BAPN."
- Data availability: "The data supporting the findings of this manuscript are available within the manuscript and its supplementary information."
- The only "random" wording near these data is "Five cohorts of 3-week-old male C57BL/6 J mice were randomly allocated to one of the following intervention groups" (Results), about group allocation. No sentence calls the weights simulated, synthetic or illustrative, and the article gives no code link.

## Finding

The complete program, column by column:

```python
import numpy as np

# Recipe for every column: draw standard normals, standardise them to mean 0 and SD 1
# (np.std with ddof 0 or 1), scale them to a mean and SD given to 2 decimals, round.

# Columns that start a fresh stream: name, seed, mice, ddof, mean, SD
FRESH = [
    ("Control 0day", 42, 12, 0, 13.99, 0.54),
    ("Control 21day", 42, 12, 0, 22.54, 1.62),
    ("Saline 0day", 42, 12, 1, 14.08, 0.52),
    ("Saline 3day", 42, 12, 0, 13.99, 0.71),
    ("Saline 6day", 42, 12, 0, 13.74, 0.68),
    ("Saline 9day", 42, 12, 1, 13.71, 0.88),
    ("Saline 12day", 42, 12, 0, 14.23, 0.67),
    ("Saline 15day", 42, 12, 1, 14.31, 0.73),
    ("Saline 18day", 42, 9, 0, 14.42, 0.91),
    ("CD34/LNP 0day", 42, 12, 1, 13.87, 0.66),
    ("CD34/LNP 3day", 42, 12, 0, 13.409, 0.75),
    ("CD34/LNP 6day", 42, 12, 1, 13.55, 0.68),
    ("CD34/LNP 12day", 42, 12, 1, 14.11, 0.67),
    ("CD34/LNP 15day", 42, 12, 1, 14.58, 0.59),
    ("CD34/LNP 18day", 42, 8, 1, 14.55, 0.64),
    ("CD34/LNP-VEGFA mRNA 0day", 42, 12, 1, 13.65, 0.58),
    ("CD34/LNP-VEGFA mRNA 3day", 42, 12, 0, 13.53, 0.55),
    ("CD34/LNP-VEGFA mRNA 6day", 42, 12, 1, 13.88, 0.62),
    ("CD34/LNP-VEGFA mRNA 9day", 42, 12, 0, 14.07, 0.67),
    ("CD34/LNP-VEGFA mRNA 12day", 42, 12, 1, 14.25, 0.66),
    ("CD34/LNP-VEGFA mRNA 15day", 123, 12, 0, 14.68, 0.64),
    ("CD34/LNP-VEGFA mRNA 18day", 42, 8, 1, 14.81, 0.87),
    ("CD34/LNP-CAR mRNA 0day", 123, 12, 0, 14.11, 0.64),
    ("CD34/LNP-CAR mRNA 3day", 42, 12, 1, 13.57, 0.38),
    ("CD34/LNP-CAR mRNA 6day", 123, 12, 0, 13.67, 0.68),
    ("CD34/LNP-CAR mRNA 9day", 42, 12, 1, 15.75, 0.88),
    ("CD34/LNP-CAR mRNA 12day", 123, 12, 0, 17.26, 1.11),
    ("CD34/LNP-CAR mRNA 15day", 42, 12, 1, 17.97, 1.21),
    ("CD34/LNP-CAR mRNA 18day", 123, 12, 0, 19.84, 1.54),
    ("CD34/LNP-CAR mRNA 21day", 42, 10, 1, 20.56, 1.65),
]

sheet = {}
for name, seed, mice, ddof, mean, sd in FRESH:
    rs = np.random.RandomState(seed)
    z = rs.standard_normal(mice)
    z = (z - z.mean()) / z.std(ddof=ddof)
    sheet[name] = np.round(mean + sd * z, 2)

# CD34/LNP 9day (column T): seed 123, kept to 8 decimals
rs = np.random.RandomState(123)
z = rs.standard_normal(12)
z = (z - z.mean()) / z.std(ddof=0)
sheet["CD34/LNP 9day"] = np.round(13.51 + 0.48 * z, 8)

# Control 3day to 18day (columns B-G): one seed-42 stream, 12 draws per day, draws 0-71
CONTROL_STREAM = [
    ("Control 3day", 14.25, 0.67),
    ("Control 6day", 14.73, 0.65),
    ("Control 9day", 17.15, 1.10),
    ("Control 12day", 18.11, 1.23),
    ("Control 15day", 19.15, 1.64),
    ("Control 18day", 20.00, 1.54),
]
rs = np.random.RandomState(42)
for name, mean, sd in CONTROL_STREAM:
    z = rs.standard_normal(12)
    z = (z - z.mean()) / z.std(ddof=0)
    sheet[name] = np.round(mean + sd * z, 2)

# Columns B-F are published in another row order: sheet row 11 + i holds value order[i]
ROW_ORDER = {
    "Control 3day": [0, 1, 2, 6, 4, 11, 3, 7, 8, 9, 10, 5],
    "Control 6day": [0, 7, 4, 8, 10, 2, 5, 6, 1, 3, 11, 9],
    "Control 9day": [3, 4, 1, 10, 2, 6, 0, 5, 7, 8, 9, 11],
    "Control 12day": [0, 9, 5, 4, 8, 10, 7, 6, 11, 3, 2, 1],
    "Control 15day": [7, 11, 2, 6, 4, 3, 9, 10, 5, 0, 8, 1],
}
for name, order in ROW_ORDER.items():
    values = sheet[name]
    sheet[name] = [values[k] for k in order]

# write the columns, one line per column, sorted by name
for name in sorted(sheet):
    print(name + "," + ",".join(str(float(v)) for v in sheet[name]))
```

- **Recipe.** Each column is `n` standard normals, standardised with `np.std` (ddof 0 for 21 columns, ddof 1 for 16), then `mean + SD × z` rounded to 2 decimals. The means and SDs are two-decimal numbers, except CD34/LNP 3day (mean 13.409). CD34/LNP 9day (column T) is kept to 8 decimals (13.17333626, …).
- **Stream positions.** Seed 42, draws 0–11 for 22 columns, the first 8, 9 or 10 draws for the four shorter columns (standardised over those draws), and draws 12–71 for Control days 6–18 (one stream drawn 12 at a time from Control day 3). Seed 123, draws 0–11, for 6 columns.
- **Row order.** Control days 3–15 (columns B–F) hold the generated values in another row order (`ROW_ORDER`). Day 3 is the draw order with two pairs of rows exchanged; days 6–15 are reordered throughout. The order is not explained.
- **No derived columns.** The sheet has no formulas.
- The paper does not say the values were simulated.

"How to reproduce" above shows how to run it and check it.

## Published vs generated values

Five of the 37 generated columns, all rows, from `compare.csv` (generated values rounded as printed). Every other cell is in `compare.csv`.

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">Control 0day (A)</th><th colspan="2">Control 18day (G)</th><th colspan="2">Saline 3day (J)</th><th colspan="2">CD34/LNP 9day (T)</th><th colspan="2">CD34/LNP-CAR mRNA 18day (AM)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>11</td><td>14.14</td><td>14.14</td><td>18.9</td><td>18.90</td><td>14.19</td><td>14.19</td><td>13.17333626</td><td>13.17333626</td><td>18.76</td><td>18.76</td></tr>
<tr><td>12</td><td>13.66</td><td>13.66</td><td>19.42</td><td>19.42</td><td>13.56</td><td>13.56</td><td>14.05369157</td><td>14.05369157</td><td>21.58</td><td>21.58</td></tr>
<tr><td>13</td><td>14.26</td><td>14.26</td><td>17.8</td><td>17.80</td><td>14.34</td><td>14.34</td><td>13.75176936</td><td>13.75176936</td><td>20.62</td><td>20.62</td></tr>
<tr><td>14</td><td>14.92</td><td>14.92</td><td>17.64</td><td>17.64</td><td>15.21</td><td>15.21</td><td>12.99554551</td><td>12.99554551</td><td>18.19</td><td>18.19</td></tr>
<tr><td>15</td><td>13.59</td><td>13.59</td><td>21.17</td><td>21.17</td><td>13.46</td><td>13.46</td><td>13.38762911</td><td>13.38762911</td><td>19.45</td><td>19.45</td></tr>
<tr><td>16</td><td>13.59</td><td>13.59</td><td>22.13</td><td>22.13</td><td>13.46</td><td>13.46</td><td>14.33013861</td><td>14.33013861</td><td>22.47</td><td>22.47</td></tr>
<tr><td>17</td><td>14.96</td><td>14.96</td><td>19.62</td><td>19.62</td><td>15.27</td><td>15.27</td><td>12.60655141</td><td>12.60655141</td><td>16.94</td><td>16.94</td></tr>
<tr><td>18</td><td>14.35</td><td>14.35</td><td>21.51</td><td>21.51</td><td>14.46</td><td>14.46</td><td>13.45089354</td><td>13.45089354</td><td>19.65</td><td>19.65</td></tr>
<tr><td>19</td><td>13.41</td><td>13.41</td><td>20.38</td><td>20.38</td><td>13.23</td><td>13.23</td><td>14.1672096</td><td>14.16720960</td><td>21.95</td><td>21.95</td></tr>
<tr><td>20</td><td>14.18</td><td>14.18</td><td>18.61</td><td>18.61</td><td>14.24</td><td>14.24</td><td>13.26584868</td><td>13.26584868</td><td>19.06</td><td>19.06</td></tr>
<tr><td>21</td><td>13.41</td><td>13.41</td><td>20.38</td><td>20.38</td><td>13.23</td><td>13.23</td><td>13.34524397</td><td>13.34524397</td><td>19.31</td><td>19.31</td></tr>
<tr><td>22</td><td>13.41</td><td>13.41</td><td>22.45</td><td>22.45</td><td>13.23</td><td>13.23</td><td>13.59214238</td><td>13.59214238</td><td>20.1</td><td>20.10</td></tr>
</table>

## Fig. 5e compared with the Source Data

`extract_figure_points.py` reads the 40 markers and error bars of Fig. 5e from the article PDF (vector graphics), with the y axis calibrated on its own ticks (10, 15, 20, 25 g; 4.2 pt per g). The PDF places the marks on a 0.0125 g grid. `checks.py` compares each with the file's mean ± SD (ddof 1, as the caption's "mean ± s.d.") and with the generator constants (`figure_comparison.csv`).

| panel | plotted means with error bars | Source Data columns | file mean within ±0.02 g | file SD within ±0.02 g | constants (mean and SD) within ±0.02 g |
|---|---|---|---|---|---|
| Fig. 5e | 40 | 40 (440 values) | 36 of 40 | 18 of 40 | 37 of 37 generated columns |

- **The panel plots the generator's constants.** For all 37 generated columns, the plotted mean and the error bar's half-length are within 0.02 g of the column's mean and SD constants (largest differences 0.011 g in the mean and 0.006 g in the SD).
- **The file's SDs are larger.** For the 21 columns standardised with ddof 0, the file's SD (ddof 1) exceeds the bar by a factor √(12/11) for 12 mice, up to 0.093 g (Control day 15: bar 1.644, file 1.737).
- **The file's means are mostly within 0.02 g.** The four outside are CD34/LNP day 21 (plotted 15.113, file 15.187, 3 values), CD34/LNP-CAR mRNA day 21 (20.550 vs 20.586), Control day 15 (19.144 vs 19.170) and Saline day 9 (13.706 vs 13.729); the last three contain differing cells (observation 5).

## Figure overlays

The article's licence (CC BY-NC-ND 4.0) does not allow sharing adapted material, so the overlay on the published panel stays in the local `sources/` folder. The images below contain no part of the published figure. In the replot, short red dashes are Source Data values that `replay.py` reproduces, blue dashes the others; black open circles with caps are the means and error bars measured from the published Fig. 5e; orange diamonds the file's mean ± SD.

![Fig. 5e: replotted from the Source Data, with the means and error bars measured from the published panel](overlays/figure_5e_replot.png)

Fig. 5e of Zhao et al. 2026 (CC BY-NC-ND 4.0), replotted from the Source Data with the marker and error-bar positions measured from the published panel.

![Fig. 5e: plotted mean and error bar minus the Source Data mean ± SD, and minus the generator constants](overlays/figure_5e_differences.png)

Fig. 5e of Zhao et al. 2026 (CC BY-NC-ND 4.0): differences between the measured marks and the Source Data and generator values.

## Blocks by seed

One generator (NumPy's legacy `RandomState`, standard normals) with two seeds. Each block is one sheet column; `readme_tables.py` builds this table from `replay.py` and `compare.csv`.

| seed | generator | blocks (columns) | cells reproduced | draws used | where (sheet Fig5, rows 11-22) |
|---|---|---|---|---|---|
| 42 | NumPy `RandomState`, `standard_normal` | 31 | 347 | 0-71 | columns A, B, C, D, E, F, G, H, I, J, K, L, M, N, O, Q, R, S, U, V, W, Y, Z, AA, AB, AC, AE, AH, AJ, AL, AN |
| 123 | NumPy `RandomState`, `standard_normal` | 6 | 70 | 0-11 | columns T, AD, AG, AI, AK, AM |
| total | | 37 | 417 | | |

Seed 42 is restarted for 25 of its 31 columns, so draws 0–11 are reused across groups and days with different means and SDs; only Control days 3–18 run on through draws 12–71. Seed 123 is restarted for each of its 6 columns, which alternate with seed-42 columns in the CD34/LNP-CAR mRNA group (days 0, 6, 12, 18).

## Supporting observations (`python checks.py`)

1. **Draw reuse.** 22 columns use seed 42 draws 0–11 and 6 use seed 123 draws 0–11, so their 12 rows rise and fall together.
2. **Exact means and SDs.** Before any cell differs, all 37 generated columns have their constant mean and SD to within 0.005 g.
3. **n.** 33 columns hold 12 values, one 10, one 9, two 8 and three 3. The Methods give "n = 12 per group"; the Fig. 5 caption gives "n = 3" for panel e. The four columns with 8–10 values are standardised over their own draws; standardising 12 draws and keeping the first 8–10 matches 0 cells.
4. **Repeated weights.** 53 values repeat within their column, in 27 of 40 columns. Seed 42 draws 4 and 5 are −0.234153 and −0.234137, so rows 15 and 16 hold the same weight in most seed-42 columns.
5. **Differing cells.** In 14 cells the published value differs from the generated one: E21, F12, L20, Q12, Q15, R14, V17, Z13, AB13, AB20, AD13, AD18, AN15, AN16. The differences are 0.01 to 0.23 g, 13 of 14 upward. In 13 of the 14 the generated value ends in 0 at the second decimal (for example 14.00 → 14.23 in L20, 19.00 → 19.08 and 19.18 in AN15 and AN16), against 30 of the 405 reproduced 2-decimal cells.
6. **Row order.** In columns B–F, 4, 11, 11, 11 and 10 of the 12 rows hold another row's draw.
7. **Figure.** The table above.
8. **Day-21 columns with 3 values** (P, X, AF): Saline 15.7, 14.06, 14.89; CD34/LNP 15.52, 14.18, 15.86; CD34/LNP-VEGFA mRNA 15.91, 14.51, 14.33. Saline and VEGFA agree with the plotted mean ± SD; CD34/LNP does not (above).
9. **Survival sheet.** Read with Prism's event code (1 = died that day), the Fig. 5f block leaves 8 Saline mice alive before day 18, where the body-weight column has 9 values, and 4 alive before day 21 in Saline, CD34/LNP and CD34/LNP-VEGFA mRNA, where each has 3. The other day-18 and day-21 counts agree (`checks.py` prints all of them). The block's header says "0：death;1:alive", the reverse coding.

**Peer review.** The published Peer Review File (Supplementary information, four rounds, Reviewers #1–#3) does not mention body weight, Fig. 5e or the Source Data.

## Not explained

- **The 14 differing cells** (observation 5) are within 0.23 g of the generated value; no generator or arithmetic rule was found for the new values.
- **The row order of Control days 3–15** (columns B–F): the generated values are all there, in another order. No rule (sorting by another day, a seeded shuffle between the blocks) was found; a shuffle drawn from the same stream would have shifted the later blocks, which sit exactly at draws 12, 24, 36 and 48.
- **The three day-21 columns with 3 values** (P, X, AF) are not reproduced; three values are too few to test.
- **The choice of ddof** differs between columns of the same seed (observation 2), and CD34/LNP 3day needs the 3-decimal mean 13.409 (the panel plots 13.400).
- **Screen of the Control columns.** Columns C, D, E, F and B were screened again with `rngdetect` in their published order (`screen/`); it found nothing, as expected for reordered and exchanged rows. The original screen of the whole workbook flagged only sheet `Fig5`.

## Open checks

- Whether the authors have per-mouse weighing records for Fig. 5e, and the Prism file the panel was drawn from.
- The two-way ANOVA and the "p<0.001" mark on Fig. 5e were not recomputed.
- No preprint or earlier version was found (Europe PMC search for the title and for K. Zhao with Z. Jing). The group's earlier BAPN study (Zhao et al., *Biochim. Biophys. Acta Mol. Basis Dis.* 2023, 10.1016/j.bbadis.2023.166819) was not examined.
- The other sheets of the Source Data workbook were not checked beyond the original screen.

## Technical notes

- `np.random.RandomState(seed).standard_normal(n)` uses the legacy polar method on MT19937, two normals per pair of uniforms; every block here starts at draw 0 or a multiple of 12, on a pair boundary (kit label `numpy_legacy:normal:even`).
- The screen matched 131 cells in 11 columns as `a + b·z` with unrounded or 3-decimal `a`, `b`. Standardising makes the same affine map; the two-decimal constants appear only after standardisation.
- `compare.csv` pairs each cell with the draw it equals (`draw`); for columns B–F that is the draw found in the published row.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_72203_MOESM4_ESM.xlsx, sheet Fig5, T11:T22 | `np.random.seed(123)`, then `np.random.normal(13.632170469, 0.422643028, 12)` | — | 0–11 | 12 of 12 |
| F1B2 | 41467_2026_72203_MOESM4_ESM.xlsx, sheet Fig5, AI11:AI22 | `np.random.seed(123)`, then `np.random.normal(13.843, 0.599, 12)` | — | 0–11 | 12 of 12 |
| F1B3 | 41467_2026_72203_MOESM4_ESM.xlsx, sheet Fig5, AK11:AK22 | `np.random.seed(123)`, then `np.random.normal(17.544, 0.978, 12)` | — | 0–11 | 12 of 12 |
| F1B4 | 41467_2026_72203_MOESM4_ESM.xlsx, sheet Fig5, AM11:AM22 | `np.random.seed(123)`, then `np.random.normal(20.232, 1.356, 12)` | — | 0–11 | 12 of 12 |
| F1B5 | 41467_2026_72203_MOESM4_ESM.xlsx, sheet Fig5, AG11:AG22 | `np.random.seed(123)`, then `np.random.normal(14.272, 0.564, 12)` | — | 0–11 | 11 of 11 |
| F2B1 | 41467_2026_72203_MOESM4_ESM.xlsx, sheet Fig5, G11:G22 | `np.random.seed(42)`, then `np.random.normal(19.745, 1.759, 72)` | — | 60–71 | 12 of 12 |
| F2B2 | 41467_2026_72203_MOESM4_ESM.xlsx, sheet Fig5, Y11:Y22 | `np.random.seed(42)`, then `np.random.normal(13.42, 0.779, 12)` | — | 0–11 | 12 of 12 |
| F2B3 | 41467_2026_72203_MOESM4_ESM.xlsx, sheet Fig5, AA11:AA22 | `np.random.seed(42)`, then `np.random.normal(13.635, 0.832, 12)` | — | 0–11 | 12 of 12 |
| F2B4 | 41467_2026_72203_MOESM4_ESM.xlsx, sheet Fig5, AC11:AC22 | `np.random.seed(42)`, then `np.random.normal(13.987, 0.888, 12)` | — | 0–11 | 12 of 12 |
| F2B5 | 41467_2026_72203_MOESM4_ESM.xlsx, sheet Fig5, AJ11:AJ22 | `np.random.seed(42)`, then `np.random.normal(15.399, 1.184, 12)` | — | 0–11 | 12 of 12 |
| F2B6 | 41467_2026_72203_MOESM4_ESM.xlsx, sheet Fig5, AL11:AL22 | `np.random.seed(42)`, then `np.random.normal(17.489, 1.625, 12)` | — | 0–11 | 12 of 12 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `fig5e_body_weights.csv` | Source Data sheet `Fig5`, Figure 5e block (A11:AN22), transcribed with the sheet's column names |
| `fig5f_survival.csv` | Source Data sheet `Fig5`, Figure 5f survival block (A26:F86), transcribed |
| `replay.py` | regenerates the 37 columns and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated and difference for every cell, with seed and draw |
| `checks.py` | the supporting observations; writes `figure_comparison.csv` |
| `extract_figure_points.py` | reads the Fig. 5e markers and error bars from the article PDF; writes `figure_points.csv` |
| `figure_points.csv` | the 40 markers and error bars measured on the published Fig. 5e |
| `figure_comparison.csv` | plotted, file and constant mean and SD for each group and day |
| `make_overlays.py` | writes the two images in `overlays/` (and, locally, the overlay on the published panel) |
| `overlays/` | the replot and the difference plot |
| `readme_tables.py` | prints the two tables of this README from `compare.csv` |
| `screen/` | `rngdetect screen` output for Control columns B–F in published order |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python extract_figure_points.py   # needs the article PDF in sources/
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "The study was funded by the National Natural Science Foundation of China (Grant No. 8227021836, and 82570560, Jian Z), and the Tengfei Project Talent Program of the Third Affiliated Hospital of Naval Medical University (Jian Z)."
