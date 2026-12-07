"""Fonctions communes R1 : configuration, métadonnées des clips, lissage, chargement des features."""
from __future__ import annotations

import csv
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load(open(ROOT / "configs" / "r1.yaml", encoding="utf-8"))
SEED = CFG["seed"]
BANDS = list(CFG["bands"])
P = {k: ROOT / v for k, v in CFG["paths"].items()}
RESULTS = P["results_dir"]
FIGURES = P["figures_dir"]
INTERIM = P["interim_dir"]


# ---------------------------------------------------------------- métadonnées
def channel_order() -> list[str]:
    df = pd.read_excel(P["info_xlsx"], sheet_name="Channel_name_and_order")
    return [str(c).strip().upper() for c in df.iloc[:, 1]]


def clip_table() -> pd.DataFrame:
    """18 clips utilisés, dans l'ordre de présentation (position 1..18)."""
    df = pd.read_excel(P["info_xlsx"], sheet_name="German_exp_info", nrows=20)
    df = df.iloc[:, [0, 2, 3, 9, 10, 12, 13]]
    df.columns = ["stim", "film", "label_clip", "start_s", "end_s", "duree_s", "note"]
    df = df[df.note.isna()].drop(columns="note").reset_index(drop=True)
    df["position"] = np.arange(1, len(df) + 1)
    df["label"] = df.label_clip.astype(int) + 1  # négatif 0, neutre 1, positif 2
    df[["stim", "start_s", "end_s", "duree_s"]] = df[["stim", "start_s", "end_s", "duree_s"]].astype(int)
    assert len(df) == 18 and (df.end_s - df.start_s == df.duree_s).all()
    return df


# ---------------------------------------------------------------- lissage
def _movavg(x: np.ndarray, w: int) -> np.ndarray:
    from scipy.ndimage import uniform_filter1d
    return uniform_filter1d(x, size=w, axis=0, mode="nearest")


def _lds(x: np.ndarray, q: float, p0: float) -> np.ndarray:
    """Kalman + RTS, marche aléatoire, R = 1 (gains indépendants des données). x : (T, d)."""
    T = len(x)
    xf = np.empty_like(x, dtype=float)
    xp = np.empty_like(x, dtype=float)
    Pf = np.empty(T)
    Pp = np.empty(T)
    Pp[0] = p0
    xp[0] = x[0]
    for t in range(T):
        if t > 0:
            xp[t] = xf[t - 1]
            Pp[t] = Pf[t - 1] + q
        K = Pp[t] / (Pp[t] + 1.0)
        xf[t] = xp[t] + K * (x[t] - xp[t])
        Pf[t] = (1 - K) * Pp[t]
    xs = xf.copy()
    for t in range(T - 2, -1, -1):
        J = Pf[t] / Pp[t + 1]
        xs[t] = xf[t] + J * (xs[t + 1] - xp[t + 1])
    return xs


def smooth(X: np.ndarray, clip_id: np.ndarray, method: str) -> np.ndarray:
    """Lissage clip par clip (X trié par temps à l'intérieur de chaque clip). Rien n'est appris."""
    if method == "none":
        return X
    out = np.empty_like(X, dtype=float)
    for c in np.unique(clip_id):
        m = clip_id == c
        if method == "movavg":
            out[m] = _movavg(X[m], CFG["smoothing"]["movavg_window"])
        elif method == "lds":
            out[m] = _lds(X[m], CFG["smoothing"]["lds_q_over_r"], CFG["smoothing"]["lds_p0_over_r"])
        else:
            raise ValueError(method)
    return out


# ---------------------------------------------------------------- features
def load_features(sessions: list[str] | None = None) -> tuple[pd.DataFrame, dict]:
    """Concatène data/interim/features_<session>.npz. Renvoie (meta, {'de': (n,5,62), 'es': ...})."""
    sessions = sessions or CFG["sessions"]
    metas, arrs = [], {"de": [], "es": []}
    for s in sessions:
        with np.load(INTERIM / f"features_{s}.npz", allow_pickle=False) as z:
            metas.append(pd.DataFrame({k: z[k] for k in
                                       ["subject", "session", "position", "stim", "label", "win", "t_start_s"]}))
            for k in arrs:
                arrs[k].append(z[k])
    meta = pd.concat(metas, ignore_index=True)
    meta["clip_uid"] = meta.session.astype(str) + "_p" + meta.position.astype(str).str.zfill(2)
    return meta, {k: np.concatenate(v) for k, v in arrs.items()}


def asym_index() -> tuple[np.ndarray, np.ndarray]:
    ch = channel_order()
    left = np.array([ch.index(a) for a, _ in CFG["asym_pairs"]])
    right = np.array([ch.index(b) for _, b in CFG["asym_pairs"]])
    return left, right


def build_X(arrs: dict, meta: pd.DataFrame, feature: str, band: str, smoothing: str) -> np.ndarray:
    """feature ∈ {de, es, loges, dasm, rasm} ; band ∈ BANDS ∪ {total}. Lissage clip par clip, puis aplatissement.

    loges (extension J4b) = log(ES), le logarithme étant pris AVANT le lissage (comme DE, déjà logarithmique)."""
    base = {"de": "de", "dasm": "de", "rasm": "de", "es": "es", "loges": "es"}[feature]
    A = arrs[base]  # (n, 5, 62)
    bidx = list(range(5)) if band == "total" else [BANDS.index(band)]
    A = A[:, bidx, :]
    if feature == "loges":
        A = np.log(A)
    n = len(A)
    S = smooth(A.reshape(n, -1), meta.clip_uid.to_numpy(), smoothing).reshape(A.shape)
    if feature in ("dasm", "rasm"):
        L, R = asym_index()
        S = S[:, :, L] - S[:, :, R] if feature == "dasm" else S[:, :, L] / S[:, :, R]
    return S.reshape(n, -1)


# ---------------------------------------------------------------- temps
@contextmanager
def timed(step: str, detail: str = ""):
    t = time.perf_counter()
    yield
    dt = time.perf_counter() - t
    f = RESULTS / "timings.csv"
    new = not f.exists()
    with open(f, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["step", "detail", "seconds", "date"])
        w.writerow([step, detail, round(dt, 2), time.strftime("%Y-%m-%d %H:%M:%S")])
    print(f"[temps] {step} {detail}: {dt:.1f} s")
