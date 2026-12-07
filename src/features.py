"""Extraction DE et ES depuis les .cnt de SEED-GER (protocole §4) + contrôles de qualité (§9).

Usage :
    python src/features.py --sessions 1_1          # une session (test)
    python src/features.py --sessions all          # les 20 sessions
Sorties :
    data/interim/features_<session>.npz   (hors Git)  de, es : (n_fenêtres, 5, 62) + identifiants
    results/j2_qc_alignment.csv           décalage optimal Excel / enregistrement (stimuli 1 et 14)
    results/j2_qc_de.csv                  notre DE lissée vs DE fournie, clip par clip
    results/timings.csv
"""
from __future__ import annotations

import argparse
import pickle

import mne
import numpy as np
import pandas as pd
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfiltfilt

from common import BANDS, CFG, INTERIM, P, RESULTS, channel_order, clip_table, timed

PP = CFG["preprocessing"]
FS = PP["sfreq"]
NFFT = PP["nfft"]
FREQS = np.fft.rfftfreq(NFFT, 1 / FS)
TAPER = np.hanning(FS)


def load_raw(session: str) -> np.ndarray:
    raw = mne.io.read_raw_cnt(P["raw_dir"] / f"{session}.cnt", data_format=PP["cnt_data_format"],
                              recompute_n_samples=True, preload=True, verbose="ERROR")
    raw.pick(channel_order())
    raw.resample(FS, verbose="ERROR")
    raw.filter(*PP["bandpass"], verbose="ERROR")
    return raw.get_data() * 1e6  # µV, (62, n)


def es_windows(x: np.ndarray, start: int, n_win: int) -> np.ndarray:
    """ES : moyenne de |TFCT|² (Hanning 1 s, 512 points) par bande. Renvoie (n_win, 5, 62)."""
    segs = x[:, start: start + n_win * FS].reshape(x.shape[0], n_win, FS).transpose(1, 0, 2)
    spec = np.abs(np.fft.rfft(segs * TAPER, n=NFFT, axis=-1)) ** 2
    return np.stack([spec[..., (FREQS >= lo) & (FREQS <= hi)].mean(-1)
                     for lo, hi in CFG["bands"].values()], axis=1)


def de_windows(xb: list[np.ndarray], start: int, n_win: int) -> np.ndarray:
    """DE = 1/2 log(2 pi e sigma^2) du signal filtré dans chaque bande. Renvoie (n_win, 5, 62)."""
    out = []
    for x in xb:
        segs = x[:, start: start + n_win * FS].reshape(x.shape[0], n_win, FS)
        out.append(0.5 * np.log(2 * np.pi * np.e * segs.var(axis=-1)))  # (62, n_win)
    return np.stack(out, axis=0).transpose(2, 0, 1)


def provided_de(session: str) -> tuple[np.ndarray, np.ndarray]:
    with np.load(P["de_provided_dir"] / f"{session}.npz", allow_pickle=False) as z:
        tr = pickle.loads(z["train_data"].item())
        te = pickle.loads(z["test_data"].item())
    f = lambda d: np.stack([d[b] for b in BANDS], axis=1)  # (n, 5, 62)
    return f(tr), f(te)


def corr_temporal(a: np.ndarray, b: np.ndarray) -> float:
    a = (a - a.mean(0)) / a.std(0)
    b = (b - b.mean(0)) / b.std(0)
    return float(np.nanmean((a * b).mean(0)))


def corr_spatial(a: np.ndarray, b: np.ndarray) -> float:
    a = (a - a.mean(1, keepdims=True)) / a.std(1, keepdims=True)
    b = (b - b.mean(1, keepdims=True)) / b.std(1, keepdims=True)
    return float(np.nanmean((a * b).mean(1)))


def process(session: str, clips: pd.DataFrame) -> tuple[list, list]:
    subject = int(session.split("_")[0])
    with timed("features_load_resample_filter", session):
        x = load_raw(session)
    n_rec = x.shape[1] / FS
    assert n_rec >= clips.end_s.max(), f"{session}: enregistrement trop court ({n_rec:.0f} s)"

    with timed("features_de_es", session):
        sos = [butter(PP["de_filter_order"], [lo, hi], btype="band", fs=FS, output="sos")
               for lo, hi in CFG["bands"].values()]
        xb = [sosfiltfilt(s, x, axis=-1) for s in sos]
        de, es, meta = [], [], []
        for c in clips.itertuples():
            st = c.start_s * FS
            es.append(es_windows(x, st, c.duree_s))
            de.append(de_windows(xb, st, c.duree_s))
            for w in range(c.duree_s):
                meta.append((subject, session, c.position, c.stim, c.label, w, c.start_s + w))
        de, es = np.concatenate(de), np.concatenate(es)
    assert np.isfinite(de).all() and np.isfinite(es).all() and (es > 0).all()
    m = np.array(meta, dtype=object)
    INTERIM.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(INTERIM / f"features_{session}.npz", de=de.astype(np.float64), es=es,
                        subject=m[:, 0].astype(int), session=m[:, 1].astype(str),
                        position=m[:, 2].astype(int), stim=m[:, 3].astype(int),
                        label=m[:, 4].astype(int), win=m[:, 5].astype(int),
                        t_start_s=m[:, 6].astype(int))

    # ---- contrôle 1 : alignement Excel / enregistrement (log ES vs DE fournie)
    ptr, pte = provided_de(session)
    qa = []
    for stim, ref in ((1, ptr[:100]), (14, pte[:97])):
        st = int(clips.loc[clips.stim == stim, "start_s"].iloc[0])
        best = None
        for sh in range(-30, 31):
            if st + sh < 0:
                continue
            c = corr_temporal(np.log(es_windows(x, (st + sh) * FS, len(ref))).reshape(len(ref), -1),
                              ref.reshape(len(ref), -1))
            if best is None or c > best[1]:
                best = (sh, c)
            if sh == 0:
                c0 = c
        qa.append(dict(session=session, stim=stim, best_shift_s=best[0], corr_best=best[1], corr_shift0=c0,
                       flag=abs(best[0]) > 2))

    # ---- contrôle 2 : notre DE lissée (moyenne glissante 20 s) vs DE fournie, clip par clip
    qd = []
    lens_tr = list(clips.duree_s[:12])
    lens_tr[0] = len(ptr) - sum(lens_tr[1:])  # premier clip raccourci dans la DE fournie (127)
    prov_clips = np.split(ptr, np.cumsum(lens_tr)[:-1]) + np.split(pte, np.cumsum(clips.duree_s[12:])[:-1])
    pos = 0
    for c, prov in zip(clips.itertuples(), prov_clips):
        ours = de[pos: pos + c.duree_s].reshape(c.duree_s, -1)
        pos += c.duree_s
        ours = uniform_filter1d(ours, CFG["smoothing"]["movavg_window"], axis=0, mode="nearest")
        prov = prov.reshape(len(prov), -1)
        best = max(((o, corr_temporal(ours[o: o + len(prov)], prov)) for o in range(len(ours) - len(prov) + 1)),
                   key=lambda t: t[1])
        o = best[0]
        qd.append(dict(session=session, position=c.position, stim=c.stim, n_ours=c.duree_s, n_fourni=len(prov),
                       offset_retenu=o, corr_temporelle=best[1],
                       corr_spatiale=corr_spatial(ours[o: o + len(prov)], prov)))
    return qa, qd


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sessions", default="1_1", help="'all' ou liste séparée par des virgules")
    args = ap.parse_args()
    sessions = CFG["sessions"] if args.sessions == "all" else args.sessions.split(",")
    clips = clip_table()
    RESULTS.mkdir(exist_ok=True)
    fa, fd = RESULTS / "j2_qc_alignment.csv", RESULTS / "j2_qc_de.csv"
    for s in sessions:
        qa, qd = process(s, clips)
        for f, rows in ((fa, qa), (fd, qd)):
            df = pd.DataFrame(rows)
            if f.exists():
                old = pd.read_csv(f)
                df = pd.concat([old[old.session != s], df], ignore_index=True)
            df.to_csv(f, index=False)
        print(pd.DataFrame(qa).round(3).to_string(index=False))
        d = pd.DataFrame(qd)
        print(f"{s}: corr temporelle médiane {d.corr_temporelle.median():.3f} | "
              f"corr spatiale médiane {d.corr_spatiale.median():.3f}\n")


if __name__ == "__main__":
    main()
