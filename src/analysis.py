"""Tableaux et tests statistiques à partir de results/ (aucun réentraînement).

Usage :
    python src/analysis.py            # tous les tableaux disponibles
    python src/analysis.py main       # tableau principal « article contre reproduction » seulement
Sorties : results/tables/*.md et *.csv
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from common import BANDS, CFG, RESULTS, SEED

TAB = RESULTS / "tables"
BAND_COLS = BANDS + ["total"]
SYM = {"delta": "δ", "theta": "θ", "alpha": "α", "beta": "β", "gamma": "γ", "total": "Total"}

# Duan et al. 2013, Tableau II, ligne « Ave. » (accuracy %, LDS, SVM linéaire, intra-expérience)
ARTICLE = pd.DataFrame({
    "ES":   [60.31, 62.13, 67.77, 76.16, 77.02, 76.56],
    "DE":   [54.64, 59.83, 67.29, 81.49, 84.25, 84.22],
    "DASM": [53.62, 56.82, 62.43, 79.11, 80.99, 80.96],
    "RASM": [55.32, 57.80, 60.31, 76.99, 81.87, 83.28],
}, index=BAND_COLS).T


# ---------------------------------------------------------------- utilitaires
def load(name: str) -> pd.DataFrame | None:
    f = RESULTS / f"{name}.csv"
    return pd.read_csv(f) if f.exists() else None


def per_subject(df: pd.DataFrame, metric: str = "test_bal_acc", keys=("model", "feature", "band", "smoothing")) -> pd.DataFrame:
    """Lignes sélectionnées -> score par sujet (moyenne des sessions du sujet)."""
    d = df[df.selected]
    return d.groupby(list(keys) + ["subject"])[metric].mean().reset_index()


def holm(p: np.ndarray) -> np.ndarray:
    p = np.asarray(p, float)
    o = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    run = 0.0
    for i, k in enumerate(o):
        run = max(run, (m - i) * p[k])
        adj[k] = min(1.0, run)
    return adj


def paired(a: np.ndarray, b: np.ndarray) -> dict:
    d = a - b
    rng = np.random.default_rng(SEED)
    boots = rng.choice(d, size=(CFG["stats"]["bootstrap"], len(d)), replace=True).mean(1)
    p = wilcoxon(a, b, alternative="two-sided", method="exact").pvalue if np.any(d != 0) else 1.0
    return dict(n=len(d), diff_mean=d.mean(), ci_low=np.percentile(boots, 2.5), ci_high=np.percentile(boots, 97.5),
                n_pos=int((d > 0).sum()), p_wilcoxon=p)


def fmt(m, s):
    return f"{100 * m:.1f} ± {100 * s:.1f}"


def write(df: pd.DataFrame, name: str, md: str | None = None):
    TAB.mkdir(parents=True, exist_ok=True)
    df.to_csv(TAB / f"{name}.csv", index=False)
    (TAB / f"{name}.md").write_text(md if md is not None else df.to_markdown(index=False), encoding="utf-8")
    print(f"\n### {name}\n{md if md is not None else df.to_markdown(index=False)}")


# ---------------------------------------------------------------- tableaux
def table_main():
    """Article (Tableau II, Ave.) contre reproduction (intra-séance, LDS, SVM linéaire)."""
    df = load("j3_intra")
    if df is None:
        return
    rows = []
    for feat in ["ES", "DE", "DASM", "RASM"]:
        ps = per_subject(df[(df.feature == feat.lower()) & (df.smoothing == "lds")], "test_acc")
        pb = per_subject(df[(df.feature == feat.lower()) & (df.smoothing == "lds")], "test_bal_acc")
        r = {"Feature": feat, "Source": "Article (acc., 2 classes, 6 sujets)"}
        r.update({SYM[b]: f"{ARTICLE.loc[feat, b]:.2f}" for b in BAND_COLS})
        rows.append(r)
        for lab, p in (("Reproduction acc.", ps), ("Reproduction acc. équilibrée", pb)):
            r = {"Feature": feat, "Source": f"{lab} (3 classes, 8 sujets)"}
            for b in BAND_COLS:
                v = p[p.band == b][p.columns[-1]]
                r[SYM[b]] = fmt(v.mean(), v.std()) if len(v) else "—"
            rows.append(r)
    t = pd.DataFrame(rows)
    md = ("Tableau principal — Article (Duan et al. 2013, Tableau II, ligne *Ave.*) contre reproduction "
          "(SEED-GER, intra-séance 12/6 clips, LDS, SVM linéaire, C par validation interne). "
          "Reproduction : moyenne ± écart-type sur 8 sujets, en %. Hasard : 33,3 % (acc. équilibrée).\n\n"
          + t.to_markdown(index=False))
    write(t, "table_main", md)


def table_de_vs_es():
    out = []
    for name, split in (("j3_intra", "intra"), ("j3_inter", "inter")):
        df = load(name)
        if df is None:
            continue
        for metric in ("test_bal_acc", "test_acc"):
            ps = per_subject(df[df.feature.isin(["de", "es"])], metric)
            for sm in CFG["smoothing"]["conditions"]:
                fam = []
                for b in BAND_COLS:
                    g = ps[(ps.band == b) & (ps.smoothing == sm)].pivot(index="subject", columns="feature", values=metric)
                    if g.empty or g.isna().any().any():
                        continue
                    r = paired(g["de"].to_numpy(), g["es"].to_numpy())
                    r.update(split=split, metric=metric, smoothing=sm, band=b,
                             DE=fmt(g["de"].mean(), g["de"].std()), ES=fmt(g["es"].mean(), g["es"].std()))
                    fam.append(r)
                if fam:
                    adj = holm([r["p_wilcoxon"] for r in fam])
                    for r, a in zip(fam, adj):
                        r["p_holm"] = a
                    out += fam
    if not out:
        return
    t = pd.DataFrame(out)[["split", "metric", "smoothing", "band", "DE", "ES", "diff_mean", "ci_low", "ci_high",
                           "n_pos", "n", "p_wilcoxon", "p_holm"]]
    for c in ("diff_mean", "ci_low", "ci_high"):
        t[c] = (100 * t[c]).round(1)
    t[["p_wilcoxon", "p_holm"]] = t[["p_wilcoxon", "p_holm"]].round(4)
    md = ("DE contre ES, comparaison appariée par sujet (Wilcoxon exact bilatéral, n = 8). "
          "diff = DE − ES en points de %, IC 95 % bootstrap sur les sujets ; n_pos = sujets où DE > ES ; "
          "Holm sur les 6 configurations de bande d'un même lissage. **H1** = intra, test_bal_acc, lds, total.\n\n"
          + t.to_markdown(index=False))
    write(t, "table_de_vs_es", md)


def table_gamma():
    df = load("j3_intra")
    if df is None:
        return
    ps = per_subject(df[(df.feature == "de") & (df.smoothing == "lds")])
    g = ps.pivot(index="subject", columns="band", values="test_bal_acc")
    rows = []
    for b in [x for x in BANDS if x != "gamma"]:
        r = paired(g["gamma"].to_numpy(), g[b].to_numpy())
        r.update(comparaison=f"γ − {SYM[b]}")
        rows.append(r)
    adj = holm([r["p_wilcoxon"] for r in rows])
    t = pd.DataFrame(rows)
    t["p_holm"] = adj
    t = t[["comparaison", "diff_mean", "ci_low", "ci_high", "n_pos", "n", "p_wilcoxon", "p_holm"]]
    for c in ("diff_mean", "ci_low", "ci_high"):
        t[c] = (100 * t[c]).round(1)
    rank = g.mean().sort_values(ascending=False)
    md = ("H2 — γ contre chaque autre bande (DE, LDS, intra-séance, accuracy équilibrée, Wilcoxon, Holm sur 4 tests).\n\n"
          + "Classement des bandes (moyenne sur sujets) : "
          + ", ".join(f"{SYM[b]} {100 * v:.1f}" for b, v in rank.items()) + "\n\n" + t.round(4).to_markdown(index=False))
    write(t, "table_gamma", md)


def table_smoothing():
    df = load("j3_intra")
    if df is None:
        return
    rows = []
    for feat in ("de", "es"):
        ps = per_subject(df[(df.feature == feat) & (df.band == "total")])
        for sm in CFG["smoothing"]["conditions"]:
            for metric in ("test_bal_acc",):
                v = ps[ps.smoothing == sm][metric]
                rows.append(dict(feature=feat.upper(), smoothing=sm, score=fmt(v.mean(), v.std())))
    t = pd.DataFrame(rows).pivot(index="feature", columns="smoothing", values="score")[["none", "movavg", "lds"]].reset_index()
    md = ("Effet du lissage (cf. Tableau IV de l'article : 79,78 / 83,46 / 84,22 % pour DE). "
          "Intra-séance, toutes bandes, accuracy équilibrée, moyenne ± écart-type sur 8 sujets.\n\n" + t.to_markdown(index=False))
    write(t, "table_smoothing", md)


def table_ladder():
    df = load("j2_ladder")
    if df is None:
        return
    rows = []
    for (feat, sm, model), g in per_subject(df).groupby(["feature", "smoothing", "model"]):
        a = per_subject(df, "test_acc")
        a = a[(a.feature == feat) & (a.smoothing == sm) & (a.model == model)].test_acc
        rows.append(dict(feature=feat.upper(), smoothing=sm, model=model,
                         bal_acc=fmt(g.test_bal_acc.mean(), g.test_bal_acc.std()), acc=fmt(a.mean(), a.std())))
    order = {"majority": 0, "logreg": 1, "knn": 2, "rbf": 3, "linsvc": 4}
    t = pd.DataFrame(rows).sort_values(["feature", "smoothing", "model"], key=lambda s: s.map(order) if s.name == "model" else s)
    sel = df[df.selected].groupby(["model", "feature", "smoothing"]).param.agg(lambda s: s.value_counts().to_dict())
    md = ("Échelle de baselines (intra-séance 12/6, toutes bandes, hyperparamètres par validation interne groupée par clip). "
          "Moyenne ± écart-type sur 8 sujets, en %.\n\n" + t.to_markdown(index=False)
          + "\n\nHyperparamètres retenus (nombre de sessions) :\n\n" + sel.reset_index().to_markdown(index=False))
    write(t, "table_ladder", md)


def table_qc():
    a, d = RESULTS / "j2_qc_alignment.csv", RESULTS / "j2_qc_de.csv"
    if not a.exists():
        return
    a, d = pd.read_csv(a), pd.read_csv(d)
    s = d.groupby("session")[["corr_temporelle", "corr_spatiale"]].median().round(3)
    s = s.join(a.pivot(index="session", columns="stim", values="best_shift_s").add_prefix("decalage_stim"))
    md = ("Contrôles de qualité par session : décalage optimal (s) entre horaires Excel et enregistrement "
          "(stimuli 1 et 14), et corrélations médianes (sur les 18 clips) entre notre DE lissée (20 s) et la DE fournie.\n\n"
          + s.reset_index().to_markdown(index=False))
    write(s.reset_index(), "table_qc", md)


TABLES = {"main": table_main, "de_vs_es": table_de_vs_es, "gamma": table_gamma, "smoothing": table_smoothing,
          "ladder": table_ladder, "qc": table_qc}

if __name__ == "__main__":
    names = sys.argv[1:] or list(TABLES)
    for n in names:
        TABLES[n]()
