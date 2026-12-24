"""Read the plotted means and error bars of Fig. 5e from the article PDF (vector graphics).

Input:  sources/10.1038--s41467-026-72203-3.pdf (page 9), the publisher's PDF from the PMC
        Open Access copy (PMC13315708). It is not redistributed here.
Output: figure_points.csv, one row per group and day: the marker centre and the two ends of
        the error bar, in grams, read with the panel's own y-axis ticks (10, 15, 20, 25 g).

The panel is drawn as one filled marker per group and day and one vertical stroke per error
bar, each in the group's colour. The legend's markers sit to the right of the day-0 tick and
are left out by position.
"""

import csv
from pathlib import Path

import fitz  # PyMuPDF

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s41467-026-72203-3.pdf"
PAGE = 8                                   # 0-based: page 9 of the article
PANEL = fitz.Rect(285, 255, 386, 330)      # plotting area of panel e, in PDF points

COLOURS = {                                # fill / stroke colour of each group, as drawn
    (0.0, 0.0, 0.0): "Control",
    (0.98, 0.25, 0.25): "Saline",
    (0.0, 0.5, 0.0): "CD34/LNP",
    (1.0, 0.5, 0.0): "CD34/LNP-VEGFA mRNA",
    (0.33, 0.63, 0.98): "CD34/LNP-CAR mRNA",
}
GROUPS = list(COLOURS.values())


def axis_ticks(page):
    """Tick marks of panel e: x ticks (days 0-21) and y ticks (10-25 g), as centre positions."""
    xs, ys = [], []
    for d in page.get_drawings():
        r = d["rect"]
        if d["type"] != "f" or not d["items"] or d["items"][0][0] != "re":
            continue
        if not (280 < r.x0 and r.x1 < 390 and 250 < r.y0 and r.y1 < 330):
            continue
        for it in d["items"][1:]:          # the first rectangle is the axis line itself
            t = it[1]
            if t.width < 1:                # x tick: thin and vertical
                xs.append((t.x0 + t.x1) / 2)
            else:                          # y tick: thin and horizontal
                ys.append((t.y0 + t.y1) / 2)
    xs.sort()
    ys.sort(reverse=True)                  # bottom (10 g) first
    return xs, ys


def main():
    page = fitz.open(PDF)[PAGE]
    xs, ys = axis_ticks(page)
    assert len(xs) == 8 and len(ys) == 4, (xs, ys)
    days = [0, 3, 6, 9, 12, 15, 18, 21]
    y_ticks_g = [10, 15, 20, 25]
    # linear calibration from the lowest and highest labelled y ticks
    g_per_pt = (y_ticks_g[-1] - y_ticks_g[0]) / (ys[0] - ys[-1])

    def to_g(y):
        return y_ticks_g[0] + (ys[0] - y) * g_per_pt

    def day_of(x):
        k = min(range(8), key=lambda i: abs(xs[i] - x))
        return days[k] if abs(xs[k] - x) < 0.5 else None

    markers, bars = {}, {}
    for d in page.get_drawings():
        r = d["rect"]
        if not PANEL.contains(r):
            continue
        colour = tuple(round(c, 2) for c in (d.get("fill") or d.get("color") or ()))
        group = COLOURS.get(colour)
        if group is None:
            continue
        cx = (r.x0 + r.x1) / 2
        day = day_of(cx)
        if day is None:
            continue
        if d["type"] == "s" and r.width < 0.1 and r.height > 1:          # error bar stroke
            bars[(group, day)] = (to_g(r.y1), to_g(r.y0))
        elif d["type"] in ("f", "fs") and 2 < r.width < 3 and 2 < r.height < 3:   # marker
            markers[(group, day)] = to_g((r.y0 + r.y1) / 2)

    with open(HERE / "figure_points.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group", "day", "marker_g", "bar_low_g", "bar_high_g",
                    "plotted_mean_g", "plotted_sd_g", "x_pt"])
        for group in GROUPS:
            for k, day in enumerate(days):
                lo, hi = bars[(group, day)]
                w.writerow([group, day, f"{markers[(group, day)]:.4f}", f"{lo:.4f}",
                            f"{hi:.4f}", f"{(lo + hi) / 2:.4f}", f"{(hi - lo) / 2:.4f}",
                            f"{xs[k]:.3f}"])
    print(f"y axis: ticks at {', '.join(f'{y:.3f}' for y in ys)} pt for "
          f"{', '.join(map(str, y_ticks_g))} g ({1 / g_per_pt:.3f} pt per g)")
    print(f"{len(markers)} markers and {len(bars)} error bars read -> figure_points.csv")


if __name__ == "__main__":
    main()
