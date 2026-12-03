#!/usr/bin/env python3
"""Visualisierung Projekt Rafa (nur Plots).

Aufgabe 1: Spaghetti-Plot (Paired Slopegraph) fuer Mental Model, pro Gruppe ein Bild.
  - 2x2 Subplots: functions | limitations / operations | total
  - X: t1 (pre), t2 (post); Y: Mental model scores (Personen-Mittel ueber die Items der Kategorie)
  - Eine Linie pro Teilnehmer. Manual = blau, Punkt, durchgezogen. Video = rot, Quadrat, gestrichelt.
Aufgabe 2: gleicher Plot-Typ fuer Trust (links, TR_06-12) und Distrust (rechts, TR_01-05), 2x1 Subplots, Y 1-7.

Aufgabe 3: gleicher Plot-Typ fuer Acceptance, Usefulness (links) und Satisfaction (rechts), 2x1, Y -2 bis +2.

Delta-Plots (RQ1-RQ3, 3 Subplots MM | AC | TR, Delta = after - before pro Person und Kategorie, Mean +- SD + hohle Rauten pro Person):
  - delta_groups_mm/ac/tr.svg : je Konstrukt eine Datei, 4 Gruppen nebeneinander je Kategorie (RQ1, RQ2)
  - delta_media_mm/ac/tr.svg  : je Konstrukt eine Datei, 2x2 Subplots (Gruppe 1-4), Handbook (=Manual) vs. Video (RQ3)
  - delta_heatmap.svg         : zweite Version, Heatmap der Mittel-Deltas

Plot-Arten (Parameter `kind`, getrennt von den Konstrukten MM/TR/AC):
  - "spaghetti": eine Linie pro Teilnehmer           -> *_spaghetti_groupN.png
  - "boxplot"  : nur Mean und SD (Boxplot ohne Box)  -> *_boxplot_groupN.png
    Mean = Marker, SD = Whisker mit Kappen (Stichproben-SD n-1 ueber die Personen-Mittel), je Material,
    zwei Elemente pro Zeitpunkt; Mean pre -> post duenn verbunden (Manual durchgezogen, Video gestrichelt).

Eingabe : output/data_clean.csv (aus preprocessing.py)
Ausgabe : output/plots/mm_spaghetti_group1-4.png, output/plots/tr_spaghetti_group1-4.png, output/plots/ac_spaghetti_group1-4.png, *_boxplot_group1-4.png (mm, tr, ac)
Start   : python3 visualization.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

from analysis import AC_SUB, DELTA_CATS, MM_CAT, MM_ALL, TR_SUB, col, person_delta  # gleiche Item-Definitionen wie in der Auswertung

BASE = Path(__file__).resolve().parent
OUT = BASE / "output"
PLOTS = OUT / "plots"

STYLE = {
    "manual": {"color": "#1f4fd8", "marker": "o", "ls": "-", "label": "Manual", "dx": -0.02},
    "video": {"color": "#d62728", "marker": "s", "ls": "--", "label": "Video", "dx": 0.02},
}
PANELS = [("functions", MM_CAT["functions"], "Functions"),
          ("limitations", MM_CAT["limitations"], "Limitations"),
          ("operations", MM_CAT["operations"], "Operations"),
          ("total", MM_ALL, "Total")]


def person_scores(d, construct, items, t):
    return d[[col(construct, t, i) for i in items]].mean(axis=1)


def draw_spaghetti(ax, d, construct, items, title, ylabel, ylim):
    """Eine Linie pro Teilnehmer von t1 nach t2, getrennt nach Material."""
    s1, s2 = person_scores(d, construct, items, 1), person_scores(d, construct, items, 2)
    for medium, st in STYLE.items():
        m = d["medium"] == medium
        for a, b in zip(s1[m], s2[m]):
            ax.plot([0 + st["dx"], 1 + st["dx"]], [a, b], color=st["color"], ls=st["ls"],
                    lw=1.4, alpha=0.8, marker=st["marker"], ms=6, clip_on=False)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["t1 (pre)", "t2 (post)"])
    ax.set_xlim(-0.3, 1.3)
    ax.set_ylim(*ylim)
    ax.set_yticks(range(ylim[0], ylim[1] + 1))
    ax.tick_params(labelleft=True)
    ax.set_title(title, fontsize=12)
    ax.grid(True, alpha=0.4)
    ax.set_xlabel("Measurement time point")
    ax.set_ylabel(ylabel)


def draw_meansd(ax, d, construct, items, title, ylabel, ylim):
    """Boxplot ohne Box: Mean (Marker) +- SD (Whisker) pro Material und Zeitpunkt."""
    s = {1: person_scores(d, construct, items, 1), 2: person_scores(d, construct, items, 2)}
    for medium, st in STYLE.items():
        m = d["medium"] == medium
        mean = [s[t][m].mean() for t in (1, 2)]
        sd = [s[t][m].std(ddof=1) if m.sum() > 1 else 0.0 for t in (1, 2)]
        xs = [0 + st["dx"] * 3, 1 + st["dx"] * 3]
        ax.plot(xs, mean, color=st["color"], ls=st["ls"], lw=1.0, alpha=0.6)
        ax.errorbar(xs, mean, yerr=sd, fmt=st["marker"], color=st["color"], ms=8, capsize=6,
                    elinewidth=1.8, capthick=1.8, clip_on=False)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["t1 (pre)", "t2 (post)"])
    ax.set_xlim(-0.3, 1.3)
    ax.set_ylim(*ylim)
    ax.set_yticks(range(ylim[0], ylim[1] + 1))
    ax.tick_params(labelleft=True)
    ax.set_title(title, fontsize=12)
    ax.grid(True, alpha=0.4)
    ax.set_xlabel("Measurement time point")
    ax.set_ylabel(ylabel)


DRAWERS = {"spaghetti": draw_spaghetti, "boxplot": draw_meansd}


def legend_handles(d):
    return [Line2D([0], [0], color=st["color"], ls=st["ls"], marker=st["marker"], ms=7, lw=1.6,
                   label="%s (n=%d)" % (st["label"], int((d["medium"] == m).sum())))
            for m, st in STYLE.items()]


def plot_mm(df, g, kind="spaghetti"):
    d = df[df["group"] == g]
    fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
    for ax, (key, items, title) in zip(axes.ravel(), PANELS):
        DRAWERS[kind](ax, d, "MM", items, title, "Mental model scores", (1, 6))
    fig.legend(handles=legend_handles(d), loc="upper right", frameon=True)
    fig.suptitle("Mental Model Scores for group %d" % g, fontsize=14, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    path = PLOTS / ("mm_%s_group%d.png" % (kind, g))
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_tr(df, g, kind="spaghetti"):
    d = df[df["group"] == g]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    DRAWERS[kind](axes[0], d, "TR", TR_SUB["trust"], "Trust", "Trust", (1, 7))
    DRAWERS[kind](axes[1], d, "TR", TR_SUB["distrust"], "Distrust", "Distrust", (1, 7))
    fig.legend(handles=legend_handles(d), loc="upper right", frameon=True)
    fig.suptitle("Trust and Distrust Group %d" % g, fontsize=14, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    path = PLOTS / ("tr_%s_group%d.png" % (kind, g))
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def plot_ac(df, g, kind="spaghetti"):
    d = df[df["group"] == g]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    DRAWERS[kind](axes[0], d, "AC", AC_SUB["usefulness"], "Usefulness", "Usefulness Scores", (-2, 2))
    DRAWERS[kind](axes[1], d, "AC", AC_SUB["satisfaction"], "Satisfaction", "Satisfaction Scores", (-2, 2))
    fig.legend(handles=legend_handles(d), loc="upper right", frameon=True)
    fig.suptitle("Acceptance Scores for Group %d" % g, fontsize=14, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    path = PLOTS / ("ac_%s_group%d.png" % (kind, g))
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ---- Delta-Plots (RQ1-RQ3): Delta = after - before pro Person und Kategorie ----
GROUP_COLORS = {1: "#1f77b4", 2: "#ff7f0e", 3: "#2ca02c", 4: "#9467bd"}
CONSTRUCTS = [("MM", "Mental Model"), ("AC", "Acceptance"), ("TR", "Trust")]
CAT_LABEL = {"functions": "Functions", "limitations": "Limitations", "operations": "Operations",
             "usefulness": "Usefulness", "satisfaction": "Satisfaction", "trust": "Trust", "distrust": "Distrust"}
WIDTH_RATIOS = [3, 2, 2]
MEDIA_LABEL = {"manual": "Handbook", "video": "Video"}  # Legende der delta_media-Plots


def draw_delta(ax, construct, series, title=None):
    """series: Liste (Label, Teilmenge, Farbe, Marker). Pro Kategorie ein Block je Serie:
    Mean (grosser gefuellter Marker) +- SD (Whisker); jede Person als kleine hohle Raute (leichter Jitter)."""
    rng = np.random.RandomState(0)
    cats = [(n, it) for c, n, it in DELTA_CATS if c == construct]
    k = len(series)
    for ci, (name, items) in enumerate(cats):
        for si, (label, d, color, marker) in enumerate(series):
            x = ci + (si - (k - 1) / 2) * (0.7 / k)
            dl = person_delta(d, construct, items).dropna()
            if len(dl) == 0:
                continue
            ax.scatter(x + rng.uniform(-0.06, 0.06, len(dl)), dl, facecolors="none", edgecolors=color, alpha=0.9,
                       s=26, marker="D", linewidths=1.1, zorder=2)
            sd = dl.std(ddof=1) if len(dl) > 1 else 0.0
            ax.errorbar([x], [dl.mean()], yerr=[sd], fmt=marker, color=color, mec="black", mew=1.0, ms=10,
                        capsize=5, elinewidth=1.8, capthick=1.8, zorder=3)
    ax.axhline(0, color="black", lw=1)
    for x in range(len(cats) - 1):  # vertikale Trennlinien zwischen den Kategorien
        ax.axvline(x + 0.5, color="grey", lw=1, ls="-", alpha=0.7, zorder=1)
    ax.set_xticks(range(len(cats)))
    ax.set_xticklabels([CAT_LABEL[n] for n, _ in cats])
    ax.set_xlim(-0.6, len(cats) - 0.4)
    ax.grid(True, axis="y", alpha=0.4)
    ax.set_ylabel("Delta (post-pre)")
    if title:
        ax.set_title(title, fontsize=12)


def legend_for(series, title=None):
    return dict(handles=[Line2D([0], [0], color=c, marker=m, mec="black", ls="", ms=9, label="%s (n=%d)" % (lab, len(d)))
                         for lab, d, c, m in series], loc="upper right", frameon=True, title=title)


def n_cats(construct):
    return sum(1 for c, _, _ in DELTA_CATS if c == construct)


def plot_delta_groups(df):
    """RQ1/RQ2: pro Konstrukt eine SVG-Datei, Delta pro Material-Variante (Gruppe 1-4), Manual+Video zusammen."""
    series = [("Material Variant %d" % g, df[df["group"] == g], GROUP_COLORS[g], "o") for g in sorted(df["group"].unique())]
    paths = []
    for construct, cname in CONSTRUCTS:
        fig, ax = plt.subplots(figsize=(3.0 * n_cats(construct) + 2.5, 5.2))
        draw_delta(ax, construct, series)
        ax.set_title("Change in %s" % cname, fontsize=14, fontweight="bold")
        ax.legend(**{k: v_ for k, v_ in legend_for(series).items() if k != "loc"}, loc="best")
        fig.tight_layout()
        path = PLOTS / ("delta_groups_%s.svg" % construct.lower())
        fig.savefig(path)
        plt.close(fig)
        paths.append(path)
    return paths


def plot_delta_media(df):
    """RQ3: pro Konstrukt eine SVG-Datei mit 2x2 Subplots (Gruppe 1-4), Manual vs. Video, gemeinsame Y-Achse."""
    groups = sorted(df["group"].unique())
    paths = []
    for construct, cname in CONSTRUCTS:
        fig, axes = plt.subplots(2, 2, figsize=(5.0 * n_cats(construct) / 2 + 5, 9), sharey=True)
        for ax, g in zip(axes.ravel(), groups):
            series = [(MEDIA_LABEL[m], df[(df["group"] == g) & (df["medium"] == m)], st["color"], st["marker"])
                      for m, st in STYLE.items()]
            draw_delta(ax, construct, series,
                       title="Material Variant %d" % g)
        handles = [Line2D([0], [0], color=st["color"], marker=st["marker"], mec="black", ls="", ms=9,
                          label="%s (n=%d)" % (MEDIA_LABEL[m], int((df["medium"] == m).sum())))
                   for m, st in STYLE.items()]
        for g in groups:  # n pro Material-Variante und Medium (Text-Eintraege ohne Symbol)
            n_h = int(((df["group"] == g) & (df["medium"] == "manual")).sum())
            n_v = int(((df["group"] == g) & (df["medium"] == "video")).sum())
            handles.append(Line2D([], [], ls="", label="Material Variant %d: Handbook n=%d, Video n=%d" % (g, n_h, n_v)))
        fig.legend(handles=handles, loc="lower center", ncol=2, frameon=True, fontsize=10)
        fig.suptitle("Change in %s" % cname, fontsize=14, fontweight="bold")
        fig.tight_layout(rect=(0, 0.12, 1, 0.95))
        path = PLOTS / ("delta_media_%s.svg" % construct.lower())
        fig.savefig(path)
        plt.close(fig)
        paths.append(path)
    return paths


def plot_delta_heatmap(df):
    """Zweite Version: Heatmap der Mittel-Deltas, Zeilen = Gruppen und Gruppe x Material, Spalten = 7 Kategorien.
    Farbe pro Spalte symmetrisch um 0 (Skalen der Konstrukte sind verschieden)."""
    rows = [("Material Variant %d (all)" % g, df[df["group"] == g]) for g in sorted(df["group"].unique())]
    for g in sorted(df["group"].unique()):
        for m, st in STYLE.items():
            rows.append(("Material Variant %d %s" % (g, MEDIA_LABEL[m]), df[(df["group"] == g) & (df["medium"] == m)]))
    cats = [(c, n, it) for c, n, it in DELTA_CATS]
    mat = np.array([[person_delta(d, c, it).mean() for c, n, it in cats] for _, d in rows])
    ns = [len(d) for _, d in rows]
    fig, ax = plt.subplots(figsize=(11, 7.5))
    cmap, lims = plt.get_cmap("RdBu_r"), []
    for j in range(mat.shape[1]):
        lim = np.nanmax(np.abs(mat[:, j])) or 1
        lims.append(lim)
        ax.imshow(np.where(np.arange(mat.shape[1]) == j, mat, np.nan)[:, [j]].reshape(-1, 1),
                  extent=(j - 0.5, j + 0.5, len(rows) - 0.5, -0.5), cmap="RdBu_r", vmin=-lim, vmax=lim, aspect="auto")
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            r, g_, b, _ = cmap((mat[i, j] / lims[j] + 1) / 2)
            dark = 0.299 * r + 0.587 * g_ + 0.114 * b < 0.45
            ax.text(j, i, "%+.2f" % mat[i, j], ha="center", va="center", fontsize=10,
                    color="white" if dark else "black")
    ax.set_xlim(-0.5, len(cats) - 0.5)
    ax.set_ylim(len(rows) - 0.5, -0.5)
    ax.set_xticks(range(len(cats)))
    ax.set_xticklabels(["%s\n%s" % (c, CAT_LABEL[n]) for c, n, _ in cats])
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(["%s (n=%d)" % (lab, n) for (lab, _), n in zip(rows, ns)])
    ax.axhline(3.5, color="black", lw=2)
    for x in (2.5, 4.5):
        ax.axvline(x, color="black", lw=2)
    ax.set_title("Mean change (after - before) per category; colour scaled per column, red = increase, blue = decrease",
                 fontsize=11, pad=48)
    fig.tight_layout()
    path = PLOTS / "delta_heatmap.svg"
    fig.savefig(path)
    plt.close(fig)
    return path


def main():
    PLOTS.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(OUT / "data_clean.csv")
    for kind in DRAWERS:
        for g in sorted(df["group"].unique()):
            for plot in (plot_mm, plot_tr, plot_ac):
                print("geschrieben:", plot(df, g, kind))
    [print("geschrieben:", p) for p in plot_delta_groups(df)]
    [print("geschrieben:", p) for p in plot_delta_media(df)]
    print("geschrieben:", plot_delta_heatmap(df))


if __name__ == "__main__":
    main()
