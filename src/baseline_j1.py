"""J1 — Première baseline (carte, section 5).

Sujet 1, session 1 (fichier 1_1), DE fournie (fenêtres de 1 s, déjà lissée par les auteurs),
découpage fourni par les auteurs : 12 premiers clips = apprentissage, 6 derniers = test.

Modèles :
  - classe majoritaire (DummyClassifier, most_frequent) ;
  - SVM linéaire, paramètres par défaut (LinearSVC), dans un Pipeline avec
    StandardScaler ajusté sur l'apprentissage seulement (carte, section 3) ;
  - à titre indicatif : le même SVM linéaire sans standardisation.

Usage :
    python src/baseline_j1.py [--session 1_1]
Sortie : results/j1_baseline_<session>.csv
"""
from __future__ import annotations

import argparse
import pickle
import platform
import time
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parents[1]
DE_DIR = ROOT / "data" / "SEED_GER" / "SEED_GER" / "German" / "02-EEG-DE-features" / "eeg_used_1s"
BANDS = ["delta", "theta", "alpha", "beta", "gamma"]
SEED = 0


def load_session(session: str):
    """Renvoie X_train, y_train, X_test, y_test (features = 5 bandes x 62 canaux, ordre bande-major)."""
    with np.load(DE_DIR / f"{session}.npz", allow_pickle=False) as npz:
        # Dictionnaires sérialisés par les auteurs (fichiers officiels du jeu de données).
        tr = pickle.loads(npz["train_data"].item())
        te = pickle.loads(npz["test_data"].item())
        y_tr = npz["train_label"].astype(int)
        y_te = npz["test_label"].astype(int)
    X_tr = np.hstack([tr[b] for b in BANDS])
    X_te = np.hstack([te[b] for b in BANDS])
    return X_tr, y_tr, X_te, y_te


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", default="1_1")
    args = ap.parse_args()

    t0 = time.perf_counter()
    X_tr, y_tr, X_te, y_te = load_session(args.session)
    t_load = time.perf_counter() - t0
    print(f"Session {args.session}: X_train {X_tr.shape}, X_test {X_te.shape}, chargement {t_load:.2f} s")
    print("Classes train:", dict(zip(*np.unique(y_tr, return_counts=True))),
          "| test:", dict(zip(*np.unique(y_te, return_counts=True))))

    models = {
        "majoritaire": DummyClassifier(strategy="most_frequent"),
        "linsvc_defaut_scaled": make_pipeline(StandardScaler(), LinearSVC(random_state=SEED)),
        "linsvc_defaut_brut": LinearSVC(random_state=SEED),
    }
    rows = []
    for name, model in models.items():
        t = time.perf_counter()
        model.fit(X_tr, y_tr)
        t_fit = time.perf_counter() - t
        t = time.perf_counter()
        y_pred = model.predict(X_te)
        t_pred = time.perf_counter() - t
        rows.append(dict(
            session=args.session, modele=name, feature="DE_fournie_deja_lissee", lissage="deja_lisse_par_auteurs",
            n_train=len(y_tr), n_test=len(y_te),
            accuracy=accuracy_score(y_te, y_pred),
            balanced_accuracy=balanced_accuracy_score(y_te, y_pred),
            t_fit_s=t_fit, t_predict_s=t_pred, seed=SEED,
        ))
    df = pd.DataFrame(rows)
    out = ROOT / "results" / f"j1_baseline_{args.session}.csv"
    out.parent.mkdir(exist_ok=True)
    df.to_csv(out, index=False)
    with pd.option_context("display.width", 200, "display.float_format", "{:.4f}".format):
        print(df[["modele", "accuracy", "balanced_accuracy", "t_fit_s", "t_predict_s"]].to_string(index=False))
    print(f"\nMachine : {platform.processor()} | Python {platform.python_version()} | "
          f"numpy {np.__version__} | scikit-learn {sklearn.__version__}")
    print(f"Résultats -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
