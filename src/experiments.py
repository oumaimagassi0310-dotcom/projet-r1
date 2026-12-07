"""Expériences de classification R1 (protocole §6–§8, §11).

Usage :
    python src/experiments.py ladder  [--sessions 1_1]   # J2 : échelle de baselines (intra-séance)
    python src/experiments.py intra   [--sessions 1_1]   # J3 : SVM linéaire, DE/ES/DASM/RASM, bandes, lissages
    python src/experiments.py inter                       # J3 : inter-sujets (LeaveOneGroupOut)
    python src/experiments.py windowsplit                 # J4a : découpage par fenêtres (fuite)

Pour chaque valeur d'hyperparamètre on enregistre le score de validation interne ET le score de
test. La sélection (colonne `selected`) n'utilise QUE la validation interne ; les scores de test
par valeur ne servent qu'à l'analyse de la faiblesse « réglage sur le test » (J4a).

Reprise : chaque session (ou pli) est sauvegardée dès qu'elle est terminée dans results/partial/<expérience>/ ;
une relance saute ce qui est déjà calculé. L'avancement est écrit dans le log (heure, n/N, reste estimé).

Sorties : results/<expérience>.csv (une ligne par unité × modèle × feature × bande × lissage × valeur)
          results/preds_<expérience>.npz (prédictions du modèle sélectionné, par unité de test)
"""
from __future__ import annotations

import argparse
import hashlib
import os
import time
import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.dummy import DummyClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, balanced_accuracy_score
from sklearn.model_selection import GroupKFold, StratifiedKFold, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC, LinearSVC

from common import BANDS, CFG, RESULTS, SEED, build_X, load_features, timed

M = CFG["models"]
PARTIAL = RESULTS / "partial"
SMOOTHINGS = CFG["smoothing"]["conditions"]
BAND_CONFIGS = BANDS + ["total"]


# ---------------------------------------------------------------- modèles
def grid(model: str, inter: bool = False) -> list:
    return {"majority": [None],
            "logreg": M["logreg"]["C"],
            "knn": M["knn"]["k"],
            "rbf": [(c, g) for c in M["rbf"]["C"] for g in M["rbf"]["gamma_factor"]],
            "linsvc": M["linsvc"]["C_inter"] if inter else M["linsvc"]["C"]}[model]


def make(model: str, p, n_features: int):
    if model == "majority":
        est = DummyClassifier(strategy="most_frequent")
    elif model == "logreg":
        est = LogisticRegression(C=p, max_iter=M["logreg"]["max_iter"], random_state=SEED)
    elif model == "knn":
        est = KNeighborsClassifier(n_neighbors=p)
    elif model == "rbf":
        est = SVC(C=p[0], gamma=p[1] / n_features, random_state=SEED)  # 'scale' = 1/n_features après standardisation
    elif model == "linsvc":
        est = LinearSVC(C=p, dual=False, max_iter=M["linsvc"]["max_iter"], random_state=SEED)
    return make_pipeline(StandardScaler(), est)


def ids_hash(idx: np.ndarray) -> str:
    return hashlib.md5(np.sort(idx).astype(np.int64).tobytes()).hexdigest()[:12]


def evaluate(model, X, y, tr, te, inner, inter=False):
    """Pour chaque valeur de la grille : score interne moyen + score de test. Sélection sur l'interne."""
    rows, preds = [], {}
    nf = X.shape[1]
    for p in grid(model, inter):
        conv = True
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always", ConvergenceWarning)
            ib, ia = [], []
            for itr, iva in inner:
                if model == "knn" and p >= len(itr):
                    continue
                est = make(model, p, nf).fit(X[itr], y[itr])
                yp = est.predict(X[iva])
                ib.append(balanced_accuracy_score(y[iva], yp))
                ia.append(accuracy_score(y[iva], yp))
            est = make(model, p, nf).fit(X[tr], y[tr])
            yp = est.predict(X[te])
            conv = not any(issubclass(x.category, ConvergenceWarning) for x in w)
        rows.append(dict(model=model, param=str(p), inner_bal_acc=np.mean(ib), inner_acc=np.mean(ia),
                         test_bal_acc=balanced_accuracy_score(y[te], yp), test_acc=accuracy_score(y[te], yp),
                         n_train=len(tr), n_test=len(te), test_ids=ids_hash(te), converged=conv))
        preds[str(p)] = yp.astype(np.int8)
    best = int(np.argmax([r["inner_bal_acc"] for r in rows]))  # premier max = valeur la plus simple
    for i, r in enumerate(rows):
        r["selected"] = i == best
    return rows, preds[rows[best]["param"]]


# ---------------------------------------------------------------- découpages
def intra_split(meta: pd.DataFrame):
    """Train = positions 1-12, test = 13-18 ; 4 plis internes = k-ième clip de chaque classe."""
    lo, hi = CFG["split"]["intra_train_positions"]
    tr = np.where(meta.position.between(lo, hi))[0]
    te = np.where(meta.position >= CFG["split"]["intra_test_positions"][0])[0]
    assert not set(meta.clip_uid.iloc[tr]) & set(meta.clip_uid.iloc[te])
    mt = meta.iloc[tr]
    fold_of_pos = {}
    for lab in range(3):
        for k, pos in enumerate(sorted(mt.loc[mt.label == lab, "position"].unique())):
            fold_of_pos[pos] = k
    f = mt.position.map(fold_of_pos).to_numpy()
    assert set(f) == {0, 1, 2, 3}
    inner = [(tr[f != k], tr[f == k]) for k in range(4)]
    return tr, te, inner


def run_intra_session(meta, arrs, configs, models):
    rows, preds = [], {}
    tr, te, inner = intra_split(meta)
    y = meta.label.to_numpy()
    sess = meta.session.iloc[0]
    for feat, band, sm in configs:
        X = build_X(arrs, meta, feat, band, sm)
        for model in models:
            r, p = evaluate(model, X, y, tr, te, inner)
            for x in r:
                x.update(split="intra", unit=sess, subject=int(meta.subject.iloc[0]), session=sess,
                         feature=feat, band=band, smoothing=sm)
            rows += r
            preds[f"{sess}|{model}|{feat}|{band}|{sm}"] = p
    preds[f"{sess}|test_index"] = meta.index.to_numpy()[te]
    return rows, preds


def by_session(meta, arrs):
    for s, g in meta.groupby("session", sort=False):
        idx = g.index.to_numpy()
        yield g.reset_index(drop=True), {k: v[idx] for k, v in arrs.items()}, idx


def log(msg: str) -> None:
    print(f"{time.strftime('%H:%M:%S')} {msg}", flush=True)


def _keyed(key, fn, *args):
    return key, fn(*args)


def _atomic_save(d, key, rows, preds):
    """Écrit la sauvegarde d'une unité via des fichiers temporaires renommés : une coupure ne laisse pas d'unité à moitié écrite."""
    tmp_csv, tmp_npz = d / f"{key}.csv.tmp", d / f"{key}.tmp.npz"
    pd.DataFrame(rows).to_csv(tmp_csv, index=False)
    np.savez_compressed(tmp_npz, **preds)
    os.replace(tmp_npz, d / f"{key}.npz")
    os.replace(tmp_csv, d / f"{key}.csv")  # le .csv fait foi : unité terminée


def run_units(name: str, tasks: list, label: str = "unité") -> None:
    """tasks = [(clé, fonction, *args)] ; chaque fonction renvoie (rows, preds).
    Sauvegarde unité par unité dans results/partial/<name>/, saute les unités déjà calculées, journalise l'avancement."""
    d = PARTIAL / name
    d.mkdir(parents=True, exist_ok=True)
    todo = [t for t in tasks if not (d / f"{t[0]}.csv").exists()]
    n_tot, n_skip = len(tasks), len(tasks) - len(todo)
    log(f"{name} : {n_tot} {label}s, {n_skip} déjà calculées (reprise), {len(todo)} à calculer")
    if not todo:
        return
    t0 = time.perf_counter()
    gen = Parallel(n_jobs=CFG["n_jobs"], return_as="generator_unordered")(
        delayed(_keyed)(k, fn, *args) for k, fn, *args in todo)
    for i, (key, (rows, preds)) in enumerate(gen, 1):
        _atomic_save(d, key, rows, preds)
        el = time.perf_counter() - t0
        rest = el / i * (len(todo) - i)
        log(f"{name} : {label} {key} terminée ({n_skip + i}/{n_tot}), {el / 60:.1f} min écoulées, "
            f"reste estimé ≈ {rest / 60:.0f} min")


def assemble(name: str, keys: list, out: str | None = None) -> pd.DataFrame:
    """Concatène les unités sauvegardées -> results/<out>.csv et results/preds_<out>.npz."""
    d = PARTIAL / name
    out = out or name
    missing = [k for k in keys if not (d / f"{k}.csv").exists()]
    assert not missing, f"unités manquantes : {missing}"
    df = pd.concat([pd.read_csv(d / f"{k}.csv") for k in keys], ignore_index=True)
    preds = {}
    for k in keys:
        with np.load(d / f"{k}.npz", allow_pickle=False) as z:
            preds.update({n: z[n] for n in z.files})
    df.to_csv(RESULTS / f"{out}.csv", index=False)
    np.savez_compressed(RESULTS / f"preds_{out}.npz", **preds)
    log(f"{out} : {len(keys)} unités assemblées -> results/{out}.csv")
    return df


def summary(df):
    s = df[df.selected].groupby(["model", "feature", "band", "smoothing", "subject"])[["test_bal_acc", "test_acc"]].mean()
    s = s.groupby(["model", "feature", "band", "smoothing"]).agg(["mean", "std"]).round(3)
    print(s.to_string(), flush=True)


# ---------------------------------------------------------------- expériences
def exp_intra(name, configs, models, sessions):
    meta, arrs = load_features(sessions)
    tasks = [(m.session.iloc[0], run_intra_session, m, a, configs, models) for m, a, _ in by_session(meta, arrs)]
    run_units(name, tasks, label="session")
    df = assemble(name, [t[0] for t in tasks])
    assert (df.groupby("unit").test_ids.nunique() == 1).all()  # mêmes fenêtres de test pour tous les modèles
    summary(df)
    return df


def run_inter_fold(X, y, subj, win, s_test, feat, band, sm):
    tr_all = np.where(subj != s_test)[0]
    te = np.where(subj == s_test)[0]
    tr = tr_all[win[tr_all] % CFG["split"]["inter_train_stride"] == 0]
    assert not set(subj[tr]) & set(subj[te])
    gkf = GroupKFold(n_splits=CFG["split"]["inter_inner_folds"])
    inner = [(tr[a], tr[b]) for a, b in gkf.split(tr, groups=subj[tr])]
    rows, p = evaluate("linsvc", X, y, tr, te, inner, inter=True)
    for x in rows:
        x.update(split="inter", unit=f"S{s_test}", subject=int(s_test), session="all",
                 feature=feat, band=band, smoothing=sm)
    return rows, {f"S{s_test}|linsvc|{feat}|{band}|{sm}": p, f"S{s_test}|test_index": te}


def inter_keys(configs, subjects):
    return [(f"{f}_{b}_{sm}_S{s}", (f, b, sm), s) for f, b, sm in configs for s in subjects]


def exp_inter(configs, name="j3_inter"):
    meta, arrs = load_features()
    y, subj, win = meta.label.to_numpy(), meta.subject.to_numpy(), meta.win.to_numpy()
    subjects = sorted(np.unique(subj))
    allkeys = inter_keys(configs, subjects)
    d = PARTIAL / name
    for ci, cfg in enumerate(configs, 1):
        keys = [(k, s) for k, c, s in allkeys if c == cfg]
        if all((d / f"{k}.csv").exists() for k, _ in keys):
            log(f"{name} : configuration {ci}/{len(configs)} {cfg} déjà calculée")
            continue
        log(f"{name} : configuration {ci}/{len(configs)} {cfg}")
        with timed(name, "|".join(cfg)):
            X = build_X(arrs, meta, *cfg)
            run_units(name, [(k, run_inter_fold, X, y, subj, win, s, *cfg) for k, s in keys], label="pli")
    df = assemble(name, [k for k, _, _ in allkeys])
    summary(df)
    return df


def run_windowsplit_session(meta, arrs, configs):
    """Découpage naïf : fenêtres tirées au hasard (stratifié), validation interne StratifiedKFold sur fenêtres."""
    y = meta.label.to_numpy()
    idx = np.arange(len(meta))
    tr, te = train_test_split(idx, test_size=CFG["stats"]["window_split_test_fraction"],
                              stratify=y, random_state=SEED)
    skf = StratifiedKFold(n_splits=4, shuffle=True, random_state=SEED)
    inner = [(tr[a], tr[b]) for a, b in skf.split(tr, y[tr])]
    rows = []
    sess = meta.session.iloc[0]
    for feat, band, sm in configs:
        X = build_X(arrs, meta, feat, band, sm)
        r, _ = evaluate("linsvc", X, y, tr, te, inner)
        for x in r:
            x.update(split="window_random", unit=sess, subject=int(meta.subject.iloc[0]), session=sess,
                     feature=feat, band=band, smoothing=sm,
                     test_clips_also_in_train=len(set(meta.clip_uid.iloc[te]) & set(meta.clip_uid.iloc[tr])))
        rows += r
    return rows, {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("experiment", choices=["ladder", "intra", "inter", "windowsplit"])
    ap.add_argument("--sessions", default="all")
    args = ap.parse_args()
    sessions = None if args.sessions == "all" else args.sessions.split(",")
    suffix = "" if sessions is None else "_test_" + "_".join(sessions)

    if args.experiment == "ladder":
        configs = [(f, "total", sm) for f in ("de", "es") for sm in ("none", "lds")]
        with timed("ladder", args.sessions):
            exp_intra("j2_ladder" + suffix, configs, ["majority", "logreg", "knn", "rbf", "linsvc"], sessions)
    elif args.experiment == "intra":
        configs = [(f, b, sm) for f in ("de", "es") for b in BAND_CONFIGS for sm in SMOOTHINGS]
        configs += [(f, b, "lds") for f in ("dasm", "rasm") for b in ("gamma", "total")]
        with timed("intra", args.sessions):
            exp_intra("j3_intra" + suffix, configs, ["linsvc"], sessions)
    elif args.experiment == "inter":
        configs = [(f, b, sm) for f in ("de", "es") for b in BAND_CONFIGS for sm in SMOOTHINGS]
        exp_inter(configs)
    elif args.experiment == "windowsplit":
        configs = [(f, "total", sm) for f in ("de", "es") for sm in ("none", "lds")]
        meta, arrs = load_features(sessions)
        name = f"j4a_windowsplit{suffix}"
        tasks = [(m.session.iloc[0], run_windowsplit_session, m, a, configs) for m, a, _ in by_session(meta, arrs)]
        with timed("windowsplit", args.sessions):
            run_units(name, tasks, label="session")
        df = assemble(name, [t[0] for t in tasks])
        summary(df)


if __name__ == "__main__":
    main()
