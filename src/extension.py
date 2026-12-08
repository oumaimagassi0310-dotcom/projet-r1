"""J4b — Extension pré-enregistrée (reports/extension.md) : ES, log(ES), DE, mêmes plis, même modèle.

Usage :
    python src/extension.py               # calculs (intra + inter), reprise automatique ; sorties results/j4b_extension.csv
    python src/extension.py --sessions 1_1  # test sur une session (intra seulement)
    python src/extension.py --analyse     # tableau + verdict selon la règle fixée à l'avance (sans calcul)
"""
from __future__ import annotations

import argparse

import pandas as pd

from analysis import fmt, paired, per_subject, write
from common import BANDS, RESULTS, timed
from experiments import exp_inter, exp_intra

FEATS = ["es", "loges", "de"]
MARGIN, CI_BOUND = 0.02, 0.05


def compute(sessions):
    """Points de reprise : results/partial/j4b_extension*/ (une session ou un pli par fichier, sautés s'ils existent)."""
    suffix = "" if sessions is None else "_test_" + "_".join(sessions)
    configs = [(f, "total", sm) for f in FEATS for sm in ("lds", "none")]
    configs += [(f, b, "lds") for f in FEATS for b in BANDS]
    with timed("j4b_intra", "all" if sessions is None else ",".join(sessions)):
        intra = exp_intra("j4b_extension_intra" + suffix, configs, ["linsvc"], sessions)
    # exp_intra vérifie déjà que les fenêtres de test sont identiques pour ES, log(ES) et DE (assertion par session)
    parts = [intra]
    if sessions is None:
        with timed("j4b_inter", "all"):
            parts.append(exp_inter([(f, "total", "lds") for f in FEATS], name="j4b_extension_inter"))
    df = pd.concat(parts, ignore_index=True)
    df.to_csv(RESULTS / f"j4b_extension{suffix}.csv", index=False)
    print(per_subject(df, keys=("split", "feature", "band", "smoothing"))
          .groupby(["split", "feature", "band", "smoothing"]).test_bal_acc.agg(["mean", "std"]).round(3).to_string())


def verdict(dlog: dict, drest: dict) -> str:
    log_sig = dlog["diff_mean"] > 0 and dlog["p_wilcoxon"] < 0.05
    if log_sig and abs(drest["diff_mean"]) <= MARGIN and drest["ci_low"] >= -CI_BOUND and drest["ci_high"] <= CI_BOUND:
        return "H_ext SOUTENUE"
    if drest["diff_mean"] > MARGIN and drest["p_wilcoxon"] < 0.05:
        return "H_ext RÉFUTÉE — DE apporte plus que le logarithme"
    if dlog["diff_mean"] <= 0 or (dlog["p_wilcoxon"] >= 0.05 and dlog["ci_low"] <= 0 <= dlog["ci_high"]
                                  and dlog["diff_mean"] < MARGIN):
        return "H_ext RÉFUTÉE — le logarithme n'aide pas"
    if log_sig:
        return "H_ext PARTIELLEMENT SOUTENUE"
    return "NON CONCLUANT"


def analyse():
    df = pd.read_csv(RESULTS / "j4b_extension.csv")
    rows = []
    for (split, band, sm), g in df.groupby(["split", "band", "smoothing"], sort=False):
        for metric in ("test_bal_acc", "test_acc"):
            ps = per_subject(g, metric, keys=("feature",)).pivot(index="subject", columns="feature", values=metric)
            dlog = paired(ps["loges"].to_numpy(), ps["es"].to_numpy())
            drest = paired(ps["de"].to_numpy(), ps["loges"].to_numpy())
            principal = split == "intra" and band == "total" and sm == "lds" and metric == "test_bal_acc"
            rows.append(dict(
                analyse="PRINCIPALE" if principal else "exploratoire", split=split, band=band, smoothing=sm, metric=metric,
                ES=fmt(ps.es.mean(), ps.es.std()), logES=fmt(ps.loges.mean(), ps.loges.std()), DE=fmt(ps.de.mean(), ps.de.std()),
                d_log=round(100 * dlog["diff_mean"], 1), d_log_ic=f"[{100 * dlog['ci_low']:.1f} ; {100 * dlog['ci_high']:.1f}]",
                d_log_p=round(dlog["p_wilcoxon"], 4), d_log_npos=dlog["n_pos"],
                d_reste=round(100 * drest["diff_mean"], 1), d_reste_ic=f"[{100 * drest['ci_low']:.1f} ; {100 * drest['ci_high']:.1f}]",
                d_reste_p=round(drest["p_wilcoxon"], 4), d_reste_npos=drest["n_pos"],
                verdict=verdict(dlog, drest) if metric == "test_bal_acc" else ""))
    t = pd.DataFrame(rows).sort_values(["analyse", "split", "metric"], ascending=[False, True, True])
    write(t, "j4b_extension",
          "Extension — ES, log(ES), DE (SVM linéaire, mêmes plis). Scores en % (moyenne ± é.-t., 8 sujets). "
          "d_log = log(ES) − ES ; d_reste = DE − log(ES) (points, IC 95 % bootstrap, Wilcoxon exact). "
          "Verdict selon la règle pré-enregistrée (appliquée formellement à la ligne PRINCIPALE seulement).\n\n"
          + t.to_markdown(index=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sessions", default="all")
    ap.add_argument("--analyse", action="store_true")
    a = ap.parse_args()
    if a.analyse:
        analyse()
    else:
        compute(None if a.sessions == "all" else a.sessions.split(","))
