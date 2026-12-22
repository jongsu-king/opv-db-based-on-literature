#!/usr/bin/env python3
"""Draw the figures in the README from data/opv_devices.csv.

    pip install pandas numpy matplotlib
    python docs/make_figures.py

Writes docs/images/{voc_jsc,pce_hist,field_coverage}.png and prints how many records each
figure uses. Records left out by an axis range are counted, not hidden.
"""
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, LogNorm

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "images"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
# One hue, light to dark: the three layers are nested, from loose to strict.
FULL, PERF, MOL = "#b6d5f8", "#519ced", "#0f4a96"
BLUES = LinearSegmentedColormap.from_list("blues", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])

mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
    "mathtext.fontset": "custom", "mathtext.it": "sans:italic", "mathtext.rm": "sans",
    "font.size": 11, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.edgecolor": "#bdbdbd", "axes.spines.top": False, "axes.spines.right": False,
    "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.8, "savefig.dpi": 170,
})


def load():
    d = pd.read_csv(ROOT / "data" / "opv_devices.csv", low_memory=False)
    for c in ("voc", "jsc", "ff", "pce"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    perf = d["in_strict_performance_benchmark"].astype(str).str.lower() == "true"
    mol = d["in_strict_molecular_benchmark"].astype(str).str.lower() == "true"
    assert not (mol & ~perf).any(), "the molecular layer must lie inside the performance layer"
    return d, perf, mol


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=0.12, facecolor="white")
    plt.close(fig)


def voc_jsc(d, perf):
    s = d[perf & d["voc"].notna() & d["jsc"].notna()]
    x, y = (0.2, 1.4), (0, 35)
    shown = s[s["voc"].between(*x) & s["jsc"].between(*y)]
    fig, ax = plt.subplots(figsize=(7.4, 4.9))
    h = ax.hexbin(shown["voc"], shown["jsc"], gridsize=(62, 38), extent=(*x, *y), cmap=BLUES, norm=LogNorm(1, None),
                  mincnt=1, linewidths=0.2, edgecolors="white")
    v = np.linspace(x[0], x[1], 300)
    for pce in (5, 10, 15, 20):
        j = pce / (v * 0.70)
        ax.plot(v, j, color=INK2, lw=1, ls=(0, (4, 3)))
        ax.annotate(f"{pce}%", (1.4, pce / (1.4 * 0.70)), xytext=(4, 0), textcoords="offset points", va="center", fontsize=10, color=INK2)
    ax.text(1.4, 20 / (1.4 * 0.70) + 1.6, "PCE at\nFF = 70%", fontsize=9, color=INK2, va="bottom", ha="center")
    ax.set(xlim=x, ylim=y, xlabel="Open-circuit voltage (V)", ylabel="Short-circuit current density (mA cm$^{-2}$)")
    cb = fig.colorbar(h, ax=ax, pad=0.09, aspect=28)
    cb.set_label("Device records per cell")
    cb.outline.set_visible(False)
    ax.set_title(f"Strict performance benchmark, {len(shown):,} records", loc="left", fontsize=12)
    save(fig, "voc_jsc.png")
    print(f"voc_jsc: {len(shown)} shown, {len(s) - len(shown)} outside the axes")


def pce_hist(d, perf, mol):
    ok = d["pce"].between(0, 25)
    parts = [("Strict molecular benchmark", mol, MOL), ("Strict performance benchmark only", perf & ~mol, PERF), ("Rest of the full archive", ~perf, FULL)]
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    ax.hist([d.loc[m & ok, "pce"] for _, m, _ in parts], bins=np.arange(0, 25.5, 0.5), stacked=True, rwidth=0.88,
            color=[c for *_, c in parts], label=[f"{n}: {int(m.sum()):,}" for n, m, _ in parts])
    ax.grid(axis="y")
    ax.tick_params(length=0, axis="y")
    ax.set(xlim=(0, 25), ylim=(0, 1500), xlabel="Reported PCE (%)", ylabel="Device records per 0.5% step")
    hs, ls = ax.get_legend_handles_labels()
    ax.legend(hs[::-1], ls[::-1], frameon=False, loc="upper right", fontsize=10, bbox_to_anchor=(1.0, 1.04))
    ax.set_title(f"Full archive, {len(d):,} records", loc="left", fontsize=12, pad=14)
    save(fig, "pce_hist.png")
    print(f"pce_hist: {int(ok.sum())} shown, {int(d['pce'].isna().sum())} without a PCE, {int((d['pce'].notna() & ~ok).sum())} outside the axis")
    print(f"  median PCE: full {d['pce'].median():.2f}, performance {d.loc[perf, 'pce'].median():.2f}, molecular {d.loc[mol, 'pce'].median():.2f}")


def field_coverage(d, perf, mol):
    fields = [("Voc, Jsc, FF and PCE", ["voc", "jsc", "ff", "pce"]), ("Donor and acceptor SMILES", ["donor_smiles", "acceptor_smiles"]),
              ("Device type", ["device_type"]), ("Hole transport layer", ["htl"]), ("Electron transport layer", ["etl"]),
              ("Donor:acceptor ratio", ["d_a_ratio"]), ("Solvent", ["solvent"]), ("Additive", ["additive"]),
              ("Active layer thickness", ["active_layer_thickness"]), ("Annealing temperature", ["annealing_temp"])]
    layers = [("Full archive", pd.Series(True, index=d.index), FULL), ("Strict performance", perf, PERF), ("Strict molecular", mol, MOL)]
    table = {n: [100 * d.loc[m, cols].notna().all(axis=1).mean() for _, cols in fields] for n, m, _ in layers}
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 4.3), sharey=True)
    pos = np.arange(len(fields))[::-1]
    for ax, (name, m, color) in zip(axes, layers):
        ax.barh(pos, table[name], height=0.66, color=color)
        for p, v in zip(pos, table[name]):
            ax.text(v + 2, p, f"{v:.0f}", va="center", fontsize=10, color=INK)
        ax.set(xlim=(0, 116), xticks=(0, 50, 100), yticks=pos, yticklabels=[f for f, _ in fields])
        ax.set_title(f"{name}\n{int(m.sum()):,} records", loc="left", fontsize=11)
        ax.tick_params(length=0)
        ax.spines["left"].set_color("#bdbdbd")
    axes[1].set_xlabel("Records with a value (%)")
    fig.tight_layout(w_pad=1.5)
    save(fig, "field_coverage.png")
    print("field_coverage:", {k: [round(x, 1) for x in v] for k, v in table.items()})


if __name__ == "__main__":
    d, perf, mol = load()
    voc_jsc(d, perf)
    pce_hist(d, perf, mol)
    field_coverage(d, perf, mol)
