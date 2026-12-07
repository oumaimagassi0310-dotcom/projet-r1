"""J1 — Tous les sujets ont-ils vu les mêmes clips dans le même ordre ? (carte, section 4)

Les .cnt n'ont pas de trigger et l'Excel ne donne qu'un seul ordre de présentation.
On utilise la DE fournie (1 s), qui est lissée clip par clip : chaque frontière de clip
produit un saut net de la DE. Pour chaque session, on retrouve ainsi :
  - la suite des labels par clip ;
  - la durée (en fenêtres) de chaque clip, déduite des 11 (train) et 5 (test) plus grands sauts.
La suite (label, durée) est une empreinte de l'ordre des films : des durées identiques
(97 à 420 s, toutes différentes) dans toutes les sessions indiquent le même ordre.

Usage : python src/check_clip_order.py
Sortie : results/j1_clip_order.csv (une ligne par session et par clip)
"""
from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GER = ROOT / "data" / "SEED_GER" / "SEED_GER"
DE_DIR = GER / "German" / "02-EEG-DE-features" / "eeg_used_1s"
BANDS = ["delta", "theta", "alpha", "beta", "gamma"]


def excel_clips() -> pd.DataFrame:
    df = pd.read_excel(GER / "German_information.xlsx", sheet_name="German_exp_info", nrows=20)
    df = df.iloc[:, [0, 2, 3, 12, 13]]
    df.columns = ["stim", "film", "label", "duree_s", "note"]
    df = df[df.note.isna()].reset_index(drop=True)  # retire les stimuli 2 et 19 (« No use »)
    df["label_features"] = df.label + 1
    return df


def segment(X: np.ndarray, n_clips: int) -> list[int]:
    """Longueurs des clips à partir des n_clips-1 plus grands sauts de la DE lissée."""
    d = np.abs(np.diff(X, axis=0)).mean(1)
    cuts = np.sort(np.argsort(d)[::-1][: n_clips - 1] + 1)
    bounds = np.r_[0, cuts, len(X)]
    jump_ratio = float(np.sort(d)[::-1][n_clips - 2] / np.median(d))  # plus petit saut retenu / médiane
    return list(np.diff(bounds)), jump_ratio


def main() -> None:
    ex = excel_clips()
    rows, summary = [], []
    for f in sorted(DE_DIR.glob("*.npz")):
        sess = f.stem
        with np.load(f, allow_pickle=False) as npz:
            parts = {
                "train": (pickle.loads(npz["train_data"].item()), npz["train_label"].astype(int)),
                "test": (pickle.loads(npz["test_data"].item()), npz["test_label"].astype(int)),
            }
        lengths, labels, ratios = [], [], []
        for split, n_clips in (("train", 12), ("test", 6)):
            data, y = parts[split]
            X = np.hstack([data[b] for b in BANDS])
            lens, ratio = segment(X, n_clips)
            starts = np.r_[0, np.cumsum(lens)[:-1]]
            labs = [int(y[s]) for s in starts]
            pure = all(len(set(y[s:s + n])) == 1 for s, n in zip(starts, lens))
            lengths += lens
            labels += labs
            ratios.append(ratio)
            if not pure:
                print(f"ATTENTION {sess} {split}: un segment contient plusieurs labels")
        for k, (n, lab) in enumerate(zip(lengths, labels)):
            rows.append(dict(session=sess, sujet=int(sess.split("_")[0]), seance=int(sess.split("_")[1]),
                             position=k + 1, n_fenetres=int(n), label=lab,
                             stim_excel=int(ex.stim[k]), duree_excel_s=int(ex.duree_s[k]),
                             label_excel=int(ex.label_features[k])))
        summary.append(dict(session=sess, labels=tuple(labels), longueurs=tuple(int(n) for n in lengths),
                            min_saut_sur_mediane=min(ratios)))
    df = pd.DataFrame(rows)
    out = ROOT / "results" / "j1_clip_order.csv"
    df.to_csv(out, index=False)

    s = pd.DataFrame(summary)
    print("Ordre Excel (stim):", ex.stim.tolist())
    print("Labels Excel (+1) :", ex.label_features.tolist())
    print("Durées Excel (s)  :", ex.duree_s.tolist(), "\n")
    print(f"Sessions: {len(s)} | suites de labels distinctes: {s.labels.nunique()} | "
          f"suites de longueurs distinctes: {s.longueurs.nunique()}")
    print("Labels identiques à l'Excel dans toutes les sessions :",
          bool((df.label == df.label_excel).all()))
    diff = df.n_fenetres - df.duree_excel_s
    print("Écart longueur - durée Excel, par position (valeurs distinctes sur les 20 sessions) :")
    print(df.assign(ecart=diff).groupby("position").ecart.unique().to_string())
    print("\nPlus petit saut retenu / saut médian (contrôle de la segmentation) :",
          round(float(s.min_saut_sur_mediane.min()), 1))
    print(f"Résultats -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
