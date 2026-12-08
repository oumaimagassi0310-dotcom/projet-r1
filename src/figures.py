"""Figures du rapport, régénérées depuis results/ (aucun réentraînement).

Usage :
    python src/figures.py all
    python src/figures.py <nom>      # nom ∈ ladder, bands, paired, smoothing, qc, leakage, extension
Sorties : figures/<nom>.png
"""
from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis import ARTICLE, SYM, load, per_subject
from common import BANDS, FIGURES, RESULTS

# Palette de référence (skill dataviz, mode clair) : identité DE / ES / log ES fixe dans toutes les figures
COL = {"de": "#257de0", "es": "#f47230", "loges": "#00b894", "ref": "#8a8a8a"}
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2, "ytick.color": TXT2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False, "savefig.dpi": 200,
    "savefig.bbox": "tight", "text.color": TXT,
})
CHANCE = 100 / 3


def chance(ax, horizontal=True):
    ax.axhline(CHANCE, ls=":", lw=1, color=TXT2)
    ax.text(ax.get_xlim()[1], CHANCE, " hasard", va="center", ha="left", color=TXT2, fontsize=8)


def save(fig, name):
    FIGURES.mkdir(exist_ok=True)
    fig.savefig(FIGURES / f"{name}.png")
    plt.close(fig)
    print(f"figures/{name}.png")


def dots_bars(ax, x, vals_by_subject, color, label, width=0.36):
    """Barre fine = moyenne sur sujets, trait = ± écart-type, points = sujets."""
    v = 100 * np.asarray(vals_by_subject)
    ax.bar(x, v.mean(), width=width, color=color, alpha=0.85, label=label, edgecolor="white", linewidth=2)
    ax.errorbar(x, v.mean(), yerr=v.std(ddof=1), color=TXT, lw=1, capsize=2)
    jit = np.linspace(-width / 4, width / 4, len(v))
    ax.scatter(x + jit, v, s=10, color="white", edgecolor=TXT, linewidth=0.6, zorder=3)


# ---------------------------------------------------------------- figures
def fig_ladder():
    df = load("j2_ladder")
    ps = per_subject(df)
    models = ["majority", "logreg", "knn", "rbf", "linsvc"]
    names = ["Classe\nmajor.", "Rég.\nlogistique", "kNN", "SVM\nRBF", "SVM lin.\n(article)"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6), sharey=True)
    for ax, sm, title in zip(axes, ["none", "lds"], ["Sans lissage", "Lissage LDS (20 s)"]):
        for j, (feat, off) in enumerate((("de", -0.2), ("es", 0.2))):
            for i, m in enumerate(models):
                v = ps[(ps.model == m) & (ps.feature == feat) & (ps.smoothing == sm)].test_bal_acc
                dots_bars(ax, i + off, v, COL[feat], feat.upper() if i == 0 else None)
        ax.set_xticks(range(len(models)), names)
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_ylim(0, 100)
        chance(ax)
    axes[0].set_ylabel("Accuracy équilibrée (%)")
    axes[0].legend(loc="upper left", ncol=2)
    fig.suptitle("Échelle de baselines — intra-séance, toutes bandes (moyenne ± é.-t., points = 8 sujets)",
                 x=0.01, ha="left", fontsize=10)
    save(fig, "ladder")


def fig_bands():
    df = load("j3_intra")
    ps = per_subject(df[df.smoothing == "lds"])
    cols = BANDS + ["total"]
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.4), gridspec_kw={"width_ratios": [1.4, 1], "wspace": 0.35})
    ax = axes[0]
    for feat, off in (("de", -0.2), ("es", 0.2)):
        for i, b in enumerate(cols):
            v = ps[(ps.feature == feat) & (ps.band == b)].test_bal_acc
            dots_bars(ax, i + off, v, COL[feat], feat.upper() if i == 0 else None)
    ax.set_xticks(range(len(cols)), [SYM[b] for b in cols])
    ax.set_ylim(0, 100)
    chance(ax)
    ax.set_ylabel("Accuracy équilibrée (%)")
    ax.set_title("Reproduction : SEED-GER, 3 classes, 8 sujets", loc="left", fontsize=10)
    ax.legend(loc="upper left", ncol=2)
    ax = axes[1]
    x = np.arange(len(cols))
    for feat, off in (("DE", -0.2), ("ES", 0.2)):
        ax.bar(x + off, ARTICLE.loc[feat, cols], width=0.36, color=COL[feat.lower()], alpha=0.85,
               edgecolor="white", linewidth=2, label=feat)
    ax.axhline(50, ls=":", lw=1, color=TXT2)
    ax.text(x[-1] + 0.5, 50, " hasard", va="center", color=TXT2, fontsize=8)
    ax.set_xticks(x, [SYM[b] for b in cols])
    ax.set_ylim(0, 100)
    ax.set_ylabel("Accuracy (%)")
    ax.set_title("Article : Tableau II (Ave.), 2 classes, 6 sujets", loc="left", fontsize=10)
    fig.suptitle("DE contre ES par bande — intra-séance, LDS, SVM linéaire", x=0.01, ha="left", fontsize=10)
    save(fig, "bands")


def fig_paired():
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 4.0), sharey=True)
    for ax, (name, title) in zip(axes, (("j3_intra", "Intra-séance (12/6 clips)"),
                                        ("j3_inter", "Inter-sujets (LeaveOneGroupOut)"))):
        df = load(name)
        if df is None:
            ax.set_visible(False)
            continue
        ps = per_subject(df[(df.band == "total") & (df.smoothing == "lds") & df.feature.isin(["de", "es"])])
        g = 100 * ps.pivot(index="subject", columns="feature", values="test_bal_acc")
        for s, r in g.iterrows():
            up = r["de"] > r["es"]
            ax.plot([0, 1], [r["es"], r["de"]], color=COL["de"] if up else COL["ref"], lw=1.2, marker="o", ms=4)
        ax.plot([0, 1], [g["es"].mean(), g["de"].mean()], color=TXT, lw=2.4, marker="D", ms=6, label="moyenne")
        ax.set_xticks([0, 1], ["ES", "DE"])
        ax.set_xlim(-0.3, 1.3)
        ax.set_ylim(20, 100)
        chance(ax)
        n_up = int((g["de"] > g["es"]).sum())
        ax.set_title(f"{title}\nDE > ES pour {n_up}/8 sujets", loc="left", fontsize=10)
    axes[0].set_ylabel("Accuracy équilibrée (%)")
    axes[0].legend(loc="upper left")
    fig.suptitle("Comparaison appariée par sujet — toutes bandes, LDS (bleu : DE > ES ; gris : DE ≤ ES)",
                 x=0.01, y=0.99, ha="left", fontsize=10)
    fig.subplots_adjust(top=0.80)
    save(fig, "paired")


def fig_smoothing():
    df = load("j3_intra")
    ps = per_subject(df[(df.band == "total") & df.feature.isin(["de", "es"])])
    order = ["none", "movavg", "lds"]
    fig, ax = plt.subplots(figsize=(5, 3.4))
    for feat, off in (("de", -0.04), ("es", 0.04)):
        m = [100 * ps[(ps.feature == feat) & (ps.smoothing == s)].test_bal_acc.mean() for s in order]
        sd = [100 * ps[(ps.feature == feat) & (ps.smoothing == s)].test_bal_acc.std() for s in order]
        x = np.arange(3) + off
        ax.errorbar(x, m, yerr=sd, color=COL[feat], lw=2, marker="o", ms=6, capsize=3)
        ax.text(x[-1] + 0.08, m[-1], feat.upper(), color=TXT, va="center", fontsize=9)
    ax.set_xticks(range(3), ["Aucun", "Moyenne glissante\n20 s", "LDS\n(Q/R = 0,01)"])
    ax.set_ylim(20, 100)
    ax.set_xlim(-0.3, 2.5)
    chance(ax)
    ax.set_ylabel("Accuracy équilibrée (%)")
    ax.set_title("Effet du lissage — intra-séance, toutes bandes\n(moyenne ± é.-t. sur 8 sujets)", loc="left", fontsize=10)
    save(fig, "smoothing")


def fig_qc():
    d = pd.read_csv(RESULTS / "j2_qc_de.csv")
    a = pd.read_csv(RESULTS / "j2_qc_alignment.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), gridspec_kw={"width_ratios": [2, 1]})
    ax = axes[0]
    sess = list(dict.fromkeys(d.session))
    for i, s in enumerate(sess):
        g = d[d.session == s]
        ax.scatter(np.full(len(g), i) - 0.12, g.corr_spatiale, s=8, color=COL["de"], alpha=0.7,
                   label="spatiale (par fenêtre)" if i == 0 else None)
        ax.scatter(np.full(len(g), i) + 0.12, g.corr_temporelle, s=8, color=COL["ref"], alpha=0.7,
                   label="temporelle (par variable)" if i == 0 else None)
    ax.set_xticks(range(len(sess)), sess, rotation=60)
    ax.set_ylim(0, 1)
    ax.set_ylabel("Corrélation moyenne (par clip)")
    ax.set_title("Notre DE lissée (20 s) contre DE fournie — 18 clips par session", loc="left", fontsize=10)
    ax.legend(loc="lower left", ncol=2)
    ax = axes[1]
    for stim, off, c in ((1, -0.1, COL["de"]), (14, 0.1, COL["es"])):
        g = a[a.stim == stim]
        ax.scatter(g.best_shift_s + off, np.arange(len(g)), s=12, color=c, label=f"stimulus {stim}")
    ax.set_yticks(range(len(a[a.stim == 1])), a[a.stim == 1].session, fontsize=7)
    ax.set_xlim(-21, 4)
    ax.axvline(0, color=TXT2, lw=0.8)
    ax.set_xlabel("Décalage optimal (s), test grossier §9")
    ax.set_title("Alignement Excel / .cnt\n(voir contrôle fin par clip, protocole)", loc="left", fontsize=9)
    ax.legend(loc="lower right", fontsize=7)
    save(fig, "qc")


def fig_leakage():
    f = RESULTS / "tables" / "j4a_per_subject.csv"
    if not f.exists():
        print("lancer d'abord : python src/faiblesse.py")
        return
    d = pd.read_csv(f)
    # proper = configuration fixée à l'avance (toutes bandes, LDS), C par validation interne ;
    # oracle = C, bande et lissage choisis ensemble sur le test
    conds = [("proper", "Protocole fixé\n(C par valid. interne)"), ("oracle", "C, bande, lissage\nchoisis sur le test"),
             ("window_split", "Découpage\npar fenêtres")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True, gridspec_kw={"wspace": 0.2})
    for ax, feat in zip(axes, ["de", "es"]):
        g = d[d.feature == feat]
        for i, (c, _) in enumerate(conds):
            dots_bars(ax, i, g[c], COL[feat] if c == "proper" else COL["ref"], None, width=0.5)
        ax.set_xticks(range(3), [n for _, n in conds])
        ax.set_ylim(0, 105)
        chance(ax)
        ax.set_title(f"{feat.upper()} — gain artificiel : +{100 * (g.oracle - g.proper).mean():.1f} pts (test), "
                     f"+{100 * (g.window_split - g.proper).mean():.1f} pts (fenêtres)", loc="left", fontsize=9)
    axes[0].set_ylabel("Accuracy équilibrée (%)")
    fig.suptitle("Faiblesses du protocole — intra-séance, toutes bandes, SVM linéaire, 8 sujets",
                 x=0.01, ha="left", fontsize=10)
    save(fig, "leakage")


def fig_extension():
    df = load("j4b_extension")
    if df is None:
        print("lancer d'abord : python src/extension.py")
        return
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
    for ax, sm, title in zip(axes, ["lds", "none"], ["LDS (analyse principale)", "Sans lissage"]):
        # intra-séance seulement : le fichier contient aussi les plis inter-sujets (session « all »), qu'il ne faut pas
        # moyenner avec les sessions d'un sujet
        ps = per_subject(df[(df.split == "intra") & (df.smoothing == sm) & (df.band == "total")])
        for i, feat in enumerate(["es", "loges", "de"]):
            dots_bars(ax, i, ps[ps.feature == feat].test_bal_acc, COL[feat], None, width=0.5)
        g = 100 * ps.pivot(index="subject", columns="feature", values="test_bal_acc")
        for _, r in g.iterrows():
            ax.plot([0, 1, 2], [r["es"], r["loges"], r["de"]], color=GRID, lw=0.8, zorder=1)
        ax.set_xticks(range(3), ["ES", "log(ES)", "DE"])
        ax.set_ylim(0, 100)
        chance(ax)
        ax.set_title(title, loc="left", fontsize=10)
    axes[0].set_ylabel("Accuracy équilibrée (%)")
    fig.suptitle("Extension — l'avantage de DE vient-il du logarithme ? (intra-séance, toutes bandes, 8 sujets)",
                 x=0.01, y=0.99, ha="left", fontsize=10)
    fig.subplots_adjust(top=0.82)
    save(fig, "extension")


FIGS = {"ladder": fig_ladder, "bands": fig_bands, "paired": fig_paired, "smoothing": fig_smoothing,
        "qc": fig_qc, "leakage": fig_leakage, "extension": fig_extension}

if __name__ == "__main__":
    names = sys.argv[1:]
    if not names or names == ["all"]:
        names = list(FIGS)
    for n in names:
        FIGS[n]()
