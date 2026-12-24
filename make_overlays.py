"""Draw the Source Data values of Fig. 5e against the published panel.

The article is CC BY-NC-ND 4.0, so this repository commits no image of the published figure:

- overlays/figure_5e_replot.png (committed): one panel per group, on the published axis
  range. Short dashes: every per-mouse value in the Source Data (red: reproduced by
  replay.py; blue: not). Black open circle with caps: the mean and error bar measured from
  the article PDF (figure_points.csv). Orange diamond with caps: the file's own mean +- SD
  (ddof 1). No pixels of the published figure are used.
- overlays/figure_5e_differences.png (committed): for the 40 plotted means and error bars,
  plotted minus the file's mean (SD), and plotted minus the generator's constants.
- sources/overlays_local/figure_5e_overlay.png (local only, not committed): the published
  panel from the PDF, and the same panel with the file's mean +- SD drawn on it in the
  panel's own coordinates (axis calibration from its tick marks, figure_points.csv).

Reads fig5e_body_weights.csv, compare.csv, figure_points.csv, figure_comparison.csv and, for
the local overlay, sources/10.1038--s41467-026-72203-3.pdf.
"""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
GROUPS = ["Control", "Saline", "CD34/LNP", "CD34/LNP-VEGFA mRNA", "CD34/LNP-CAR mRNA"]
DAYS = [0, 3, 6, 9, 12, 15, 18, 21]
RED, BLUE, ORANGE = "#d62728", "#1f77b4", "#ff7f0e"


def load():
    table = list(csv.DictReader(open(HERE / "fig5e_body_weights.csv", newline="")))
    comp = {(r["group"], r["day"], int(r["sheet_row"])): r
            for r in csv.DictReader(open(HERE / "compare.csv", newline=""))}
    pts = {(r["group"], int(r["day"])): r
           for r in csv.DictReader(open(HERE / "figure_points.csv", newline=""))}
    figc = {(r["group"], int(r["day"])): r
            for r in csv.DictReader(open(HERE / "figure_comparison.csv", newline=""))}
    return table, comp, pts, figc


def reproduced(c):
    """A cell counts as reproduced when replay.py's generated value rounds to it."""
    if not c or not c["generated"]:
        return False
    dec = len(c["published"].split(".")[1]) if "." in c["published"] else 0
    return abs(round(float(c["generated"]), max(dec, 2)) - float(c["published"])) < 1e-9


def replot(table, comp, pts, figc):
    fig, axes = plt.subplots(1, 5, figsize=(17, 4.6), sharey=True)
    n_rep = n_other = n_const = n_file = n_gen = 0
    for ax, g in zip(axes, GROUPS):
        for day in DAYS:
            name = f"{g} {day}day"
            for r in table:
                if r[name] == "":
                    continue
                c = comp.get((g, f"{day}day", int(r["sheet_row"])))
                rep = reproduced(c)
                n_rep += rep
                n_other += not rep
                ax.plot([day - 0.9, day - 0.1], [float(r[name])] * 2,
                        color=RED if rep else BLUE, lw=1.0, alpha=0.8)
            p, fc = pts[(g, day)], figc[(g, day)]
            pm, ps = float(p["plotted_mean_g"]), float(p["plotted_sd_g"])
            fm, fs = float(fc["file_mean"]), float(fc["file_sd"])
            ax.errorbar(day + 0.5, pm, yerr=ps, fmt="o", mfc="none", mec="black",
                        ecolor="black", capsize=3, ms=5, lw=1)
            ax.errorbar(day + 1.2, fm, yerr=fs, fmt="D", mfc="none", mec=ORANGE,
                        ecolor=ORANGE, capsize=3, ms=4, lw=1)
            if fc["constant_mean"]:
                n_gen += 1
                n_const += (abs(pm - float(fc["constant_mean"])) <= 0.02
                            and abs(ps - float(fc["constant_sd"])) <= 0.02)
            n_file += abs(pm - fm) <= 0.02 and abs(ps - fs) <= 0.02
        ax.set_title(g, fontsize=10)
        ax.set_xticks(DAYS)
        ax.set_xlim(-2, 23.5)
        ax.set_ylim(10, 25)
        ax.set_xlabel("Time after initial model induction (days)", fontsize=8)
    axes[0].set_ylabel("Body weight (g)")
    handles = [
        plt.Line2D([], [], color=RED, lw=1.5, label="Source Data value reproduced by replay.py"),
        plt.Line2D([], [], color=BLUE, lw=1.5, label="Source Data value not reproduced"),
        plt.Line2D([], [], color="black", marker="o", mfc="none", ls="none",
                   label="mean and error bar measured from the published Fig. 5e"),
        plt.Line2D([], [], color=ORANGE, marker="D", mfc="none", ls="none",
                   label="mean \u00b1 SD of the Source Data values"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=8, frameon=False)
    fig.suptitle(
        f"Fig. 5e replotted from the Source Data ({n_rep} of {n_rep + n_other} values reproduced). "
        f"Plotted mean \u00b1 bar equals the generator's mean and SD constants for {n_const} of "
        f"{n_gen} columns, and the file's mean \u00b1 SD for {n_file} of 40 (\u00b10.02 g)",
        fontsize=10)
    fig.tight_layout(rect=(0, 0.07, 1, 0.94))
    out = HERE / "overlays" / "figure_5e_replot.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=110)
    plt.close(fig)
    print(f"wrote {out.relative_to(HERE)}")


def differences(figc):
    """Plotted minus file, and plotted minus constant, for the 40 means and SDs."""
    keys = [(g, d) for g in GROUPS for d in DAYS]
    x = np.arange(len(keys))
    fig, axes = plt.subplots(2, 1, figsize=(13, 6), sharex=True)
    for ax, stat in zip(axes, ["mean", "sd"]):
        pf, pc, xc = [], [], []
        for i, k in enumerate(keys):
            r = figc[k]
            pf.append(float(r[f"plotted_{stat}"]) - float(r[f"file_{stat}"]))
            if r[f"constant_{stat}"]:
                pc.append(float(r[f"plotted_{stat}"]) - float(r[f"constant_{stat}"]))
                xc.append(i)
        ax.axhspan(-0.02, 0.02, color="0.9", label="\u00b10.02 g")
        ax.plot(x, pf, "D", mfc="none", mec=ORANGE, label="plotted \u2212 Source Data value")
        ax.plot(xc, pc, "o", mfc="none", mec="black",
                label="plotted \u2212 generator constant")
        ax.axhline(0, color="0.5", lw=0.5)
        ax.set_ylabel("SD (g)" if stat == "sd" else "mean (g)")
        for j in range(1, 5):
            ax.axvline(8 * j - 0.5, color="0.7", lw=0.5)
    axes[0].legend(fontsize=8, loc="lower left")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels([f"d{d}" for g, d in keys], fontsize=7)
    for j, g in enumerate(GROUPS):
        axes[1].text(8 * j + 3.5, -0.22, g, ha="center", fontsize=8,
                     transform=axes[1].get_xaxis_transform())
    fig.suptitle("Fig. 5e: plotted mean and error bar minus the Source Data mean \u00b1 SD "
                 "(ddof 1) and minus the generator constants", fontsize=10)
    fig.tight_layout()
    out = HERE / "overlays" / "figure_5e_differences.png"
    fig.savefig(out, dpi=110)
    plt.close(fig)
    print(f"wrote {out.relative_to(HERE)}")


def local_overlay(figc, pts):
    import fitz  # PyMuPDF; only for the local overlay
    pdf = HERE / "sources" / "10.1038--s41467-026-72203-3.pdf"
    if not pdf.exists():
        print("sources/ PDF not present: local overlay skipped")
        return
    page = fitz.open(pdf)[8]
    clip = fitz.Rect(262, 244, 392, 348)
    zoom = 6
    pix = page.get_pixmap(clip=clip, matrix=fitz.Matrix(zoom, zoom))
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)[:, :, :3]
    # calibration from the panel's own ticks (same as extract_figure_points.py)
    y10, y25 = 323.571, 260.570          # y tick centres for 10 g and 25 g, PDF points

    def py(g):
        return ((y10 + (g - 10) * (y25 - y10) / 15) - clip.y0) * zoom

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.8))
    for ax in axes:
        ax.imshow(img)
        ax.axis("off")
    axes[0].set_title("Fig. 5e as published")
    ax = axes[1]
    for (g, day), p in pts.items():
        fc = figc[(g, day)]
        x = (float(p["x_pt"]) - clip.x0) * zoom + 9
        fm, fs = float(fc["file_mean"]), float(fc["file_sd"])
        ax.plot([x, x], [py(fm - fs), py(fm + fs)], color=ORANGE, lw=1)
        ax.plot(x, py(fm), marker="D", mfc="none", mec=ORANGE, ms=4)
    ax.set_title("with the Source Data mean \u00b1 SD (orange, offset right)")
    fig.tight_layout()
    out = HERE / "sources" / "overlays_local" / "figure_5e_overlay.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=110)
    plt.close(fig)
    print(f"wrote {out.relative_to(HERE)} (local only)")


if __name__ == "__main__":
    table, comp, pts, figc = load()
    replot(table, comp, pts, figc)
    differences(figc)
    local_overlay(figc, pts)
