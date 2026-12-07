"""J1 — Test de lecture d'un seul .cnt et vérification de l'alignement temporel.

1. Lit l'en-tête puis tout le signal d'UNE session avec MNE (chronométré).
2. Les .cnt de SEED-GER n'ont pas de table d'événements (aucun trigger) et leur champ
   « nombre d'échantillons » est corrompu : on force data_format="int32" et
   recompute_n_samples=True (taille déduite de la position de la table d'événements).
3. Alignement : on calcule log(puissance moyenne par bande) sur des fenêtres de 1 s
   (STFT 512 points, Hanning, 200 Hz, comme Duan et al. 2013) et on cherche le
   décalage qui maximise la corrélation temporelle avec la DE fournie, pour le premier
   clip d'apprentissage (stimulus 1) et le premier clip de test (stimulus 14), dont
   les débuts sont connus sans ambiguïté dans les .npz.
   Décalage 0 = l'horaire de l'Excel est mesuré depuis le début de l'enregistrement.

Usage : python src/check_cnt.py [--session 1_1]
Sortie : results/j1_cnt_check_<session>.json et results/j1_cnt_alignment_<session>.csv
"""
from __future__ import annotations

import argparse
import json
import pickle
import time
from pathlib import Path

import mne
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GER = ROOT / "data" / "SEED_GER" / "SEED_GER"
RAW_DIR = GER / "German" / "01-EEG-raw"
DE_DIR = GER / "German" / "02-EEG-DE-features" / "eeg_used_1s"
BANDS = {"delta": (1, 3), "theta": (4, 7), "alpha": (8, 13), "beta": (14, 30), "gamma": (31, 50)}
SFREQ = 200
NFFT = 512
N_WIN = 100  # fenêtres comparées (le clip le plus court du test fait 97 s)


def channel_order() -> list[str]:
    df = pd.read_excel(GER / "German_information.xlsx", sheet_name="Channel_name_and_order")
    return [str(c).strip().upper() for c in df.iloc[:, 1]]


def clip_table() -> pd.DataFrame:
    df = pd.read_excel(GER / "German_information.xlsx", sheet_name="German_exp_info", nrows=20)
    df = df.iloc[:, [0, 2, 3, 9, 10, 13]]
    df.columns = ["stim", "film", "label", "start_s", "end_s", "note"]
    return df


def band_logpower(x: np.ndarray, start: int, n_win: int) -> np.ndarray:
    """x : (n_ch, n_samples) à 200 Hz. Renvoie (n_win, 5*n_ch), ordre bande-major."""
    win = np.hanning(SFREQ)
    freqs = np.fft.rfftfreq(NFFT, 1 / SFREQ)
    segs = np.stack([x[:, start + i * SFREQ: start + (i + 1) * SFREQ] for i in range(n_win)])  # (w, ch, 200)
    spec = np.abs(np.fft.rfft(segs * win, n=NFFT, axis=-1)) ** 2
    feats = [np.log(spec[..., (freqs >= lo) & (freqs <= hi)].mean(-1)) for lo, hi in BANDS.values()]
    return np.concatenate(feats, axis=1)


def mean_corr(a: np.ndarray, b: np.ndarray) -> float:
    a = (a - a.mean(0)) / a.std(0)
    b = (b - b.mean(0)) / b.std(0)
    return float(np.nanmean((a * b).mean(0)))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", default="1_1")
    ap.add_argument("--max-shift", type=float, default=60.0, help="décalage max testé (s)")
    args = ap.parse_args()
    out: dict = {"session": args.session, "mne_version": mne.__version__}
    path = RAW_DIR / f"{args.session}.cnt"

    t = time.perf_counter()
    raw = mne.io.read_raw_cnt(path, data_format="int32", recompute_n_samples=True,
                              preload=False, verbose="ERROR")
    out["t_header_s"] = time.perf_counter() - t
    out.update(n_channels_file=len(raw.ch_names), sfreq_hz=raw.info["sfreq"],
               n_samples=int(raw.n_times), duration_s=raw.n_times / raw.info["sfreq"],
               n_annotations=len(raw.annotations), channels_file=raw.ch_names)

    t = time.perf_counter()
    raw.load_data(verbose="ERROR")
    out["t_load_s"] = time.perf_counter() - t

    order = channel_order()
    missing = [c for c in order if c not in raw.ch_names]
    out["channels_not_in_excel"] = [c for c in raw.ch_names if c not in order]
    out["excel_channels_missing_in_file"] = missing
    raw.pick(order)  # 62 voies EEG dans l'ordre de l'Excel (M1, M2, VEO, HEO retirés)

    t = time.perf_counter()
    raw.resample(SFREQ, verbose="ERROR")
    out["t_resample_s"] = time.perf_counter() - t
    x = raw.get_data()  # (62, n) en volts ; l'échelle n'importe pas pour une corrélation
    del raw

    clips = clip_table()
    with np.load(DE_DIR / f"{args.session}.npz", allow_pickle=False) as npz:
        tr = pickle.loads(npz["train_data"].item())
        te = pickle.loads(npz["test_data"].item())
    ref = {1: np.hstack([tr[b] for b in BANDS])[:N_WIN], 14: np.hstack([te[b] for b in BANDS])[:N_WIN]}

    t = time.perf_counter()
    rows = []
    shifts = np.arange(-args.max_shift, args.max_shift + 1e-9, 1.0)
    for stim, de_ref in ref.items():
        start_s = float(clips.loc[clips.stim == stim, "start_s"].iloc[0])
        coarse = []
        valid = shifts[(start_s + shifts >= 0) & ((start_s + shifts + N_WIN) * SFREQ <= x.shape[1])]
        for sh in valid:
            s = int(round((start_s + sh) * SFREQ))
            c = mean_corr(band_logpower(x, s, N_WIN), de_ref)
            coarse.append(c)
            rows.append(dict(stim=stim, excel_start_s=start_s, shift_s=sh, mean_corr=c, pas="1s"))
        best = valid[int(np.argmax(coarse))]
        fine = np.arange(best - 1, best + 1 + 1e-9, 0.05)
        for sh in fine[start_s + fine >= 0]:  # affinage à 50 ms
            s = int(round((start_s + sh) * SFREQ))
            rows.append(dict(stim=stim, excel_start_s=start_s, shift_s=round(sh, 3),
                             mean_corr=mean_corr(band_logpower(x, s, N_WIN), de_ref), pas="0.05s"))
    out["t_alignment_s"] = time.perf_counter() - t
    df = pd.DataFrame(rows)
    res = {}
    for stim, g in df.groupby("stim"):
        g1 = g[g.pas == "1s"]
        b = g.loc[g.mean_corr.idxmax()]
        res[int(stim)] = dict(excel_start_s=float(b.excel_start_s), best_shift_s=float(b.shift_s),
                              corr_at_best=float(b.mean_corr),
                              corr_at_shift0=float(g1.loc[g1.shift_s == 0, "mean_corr"].iloc[0]),
                              median_corr_other_shifts=float(g1.mean_corr.median()))
    out["alignment"] = res

    (ROOT / "results").mkdir(exist_ok=True)
    df.to_csv(ROOT / "results" / f"j1_cnt_alignment_{args.session}.csv", index=False)
    with open(ROOT / "results" / f"j1_cnt_check_{args.session}.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(json.dumps({k: v for k, v in out.items() if k != "channels_file"}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
