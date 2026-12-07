"""J4a — Mesure du gain artificiel dû (1) au réglage sur le test, (2) au découpage par fenêtres.

Aucun réentraînement : lit results/j3_intra.csv (scores interne ET test pour chaque valeur de C,
chaque bande et chaque lissage) et results/j4a_windowsplit.csv (produit par
`python src/experiments.py windowsplit`).

Usage : python src/faiblesse.py
Sorties : results/tables/j4a_tuning.md|csv, j4a_windowsplit.md|csv, j4a_per_subject.csv
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from analysis import fmt, paired, write
from common import RESULTS


def pick(df: pd.DataFrame, by: str) -> pd.DataFrame:
    """Pour chaque session : la ligne qui maximise `by` (inner_bal_acc = protocole correct ; test_bal_acc = oracle)."""
    idx = df.groupby("session")[by].idxmax()
    return df.loc[idx]


def subj(d: pd.DataFrame, col="test_bal_acc") -> pd.Series:
    return d.groupby("subject")[col].mean()


def main():
    intra = pd.read_csv(RESULTS / "j3_intra.csv")
    intra = intra[intra.feature.isin(["de", "es"])]
    rows, per_subject = [], []
    for feat in ("de", "es"):
        d = intra[intra.feature == feat]
        art = d[(d.band == "total") & (d.smoothing == "lds")]
        scen = {
            # (a) configuration de l'article fixée ; seul C est choisi
            "C — validation interne": pick(art, "inner_bal_acc"),
            "C — sur le test": pick(art, "test_bal_acc"),
            # (b) C, bande et lissage choisis ensemble parmi 6 × 3 × 5 = 90 combinaisons
            "C + bande + lissage — validation interne": pick(d, "inner_bal_acc"),
            "C + bande + lissage — sur le test": pick(d, "test_bal_acc"),
        }
        s = {k: subj(v) for k, v in scen.items()}
        for (proper, oracle) in (("C — validation interne", "C — sur le test"),
                                 ("C + bande + lissage — validation interne", "C + bande + lissage — sur le test")):
            r = paired(s[oracle].to_numpy(), s[proper].to_numpy())
            rows.append(dict(feature=feat.upper(), choix=proper.split(" — ")[0],
                             correct=fmt(s[proper].mean(), s[proper].std()),
                             sur_le_test=fmt(s[oracle].mean(), s[oracle].std()),
                             gain_pts=round(100 * r["diff_mean"], 1),
                             ic95=f"[{100 * r['ci_low']:.1f} ; {100 * r['ci_high']:.1f}]",
                             n_pos=r["n_pos"], p_wilcoxon=round(r["p_wilcoxon"], 4)))
        sel = scen["C + bande + lissage — validation interne"]
        orc = scen["C + bande + lissage — sur le test"]
        print(f"{feat.upper()} — configurations choisies par validation interne :",
              sel.groupby(["band", "smoothing"]).size().to_dict())
        print(f"{feat.upper()} — configurations choisies sur le test :",
              orc.groupby(["band", "smoothing"]).size().to_dict())
        per_subject.append(pd.DataFrame({"feature": feat, "proper": s["C — validation interne"],
                                         "oracle": s["C + bande + lissage — sur le test"]}))
    t = pd.DataFrame(rows)
    write(t, "j4a_tuning",
          "Faiblesse 1 — réglage sur le test. Intra-séance, accuracy équilibrée par sujet (%, moyenne ± é.-t., 8 sujets). "
          "gain = (sur le test) − (validation interne), IC 95 % bootstrap ; Wilcoxon apparié.\n\n" + t.to_markdown(index=False))

    ws = pd.read_csv(RESULTS / "j4a_windowsplit.csv")
    rows = []
    ps = pd.concat(per_subject).reset_index()
    ps["window_split"] = np.nan
    for feat in ("de", "es"):
        for sm in ("none", "lds"):
            clip = subj(intra[(intra.feature == feat) & (intra.band == "total") & (intra.smoothing == sm) & intra.selected])
            win = subj(ws[(ws.feature == feat) & (ws.smoothing == sm) & ws.selected])
            r = paired(win.to_numpy(), clip.to_numpy())
            rows.append(dict(feature=feat.upper(), lissage=sm, decoupage_clips=fmt(clip.mean(), clip.std()),
                             decoupage_fenetres=fmt(win.mean(), win.std()), gain_pts=round(100 * r["diff_mean"], 1),
                             ic95=f"[{100 * r['ci_low']:.1f} ; {100 * r['ci_high']:.1f}]",
                             n_pos=r["n_pos"], p_wilcoxon=round(r["p_wilcoxon"], 4)))
            if sm == "lds":
                ps.loc[ps.feature == feat, "window_split"] = ps.loc[ps.feature == feat, "subject"].map(win).to_numpy()
    t = pd.DataFrame(rows)
    write(t, "j4a_windowsplit",
          "Faiblesse 2 — découpage par fenêtres (aléatoire stratifié, 31 % en test, validation interne par fenêtres) "
          "contre découpage par clips (12/6, validation interne groupée par clip). Toutes bandes, SVM linéaire, "
          "accuracy équilibrée par sujet (%).\n\n" + t.to_markdown(index=False))
    leak = ws.groupby("session").test_clips_also_in_train.first()
    print(f"Découpage par fenêtres : clips de test présents aussi en apprentissage = {leak.min()}–{leak.max()} sur 18")
    ps.to_csv(RESULTS / "tables" / "j4a_per_subject.csv", index=False)


if __name__ == "__main__":
    main()
