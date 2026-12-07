"""Contrôle complémentaire : décalage optimal clip par clip (notre DE lissée 20 s vs DE fournie), décalages -30..+30 s.

Ajouté après le contrôle §9 du protocole, qui signalait des décalages (stimulus 14) dus à sa faible
résolution. Usage : python src/qc_alignment_perclip.py 2_1 1_1  -> imprime (position, début Excel, meilleur décalage, r max, r à 0).
"""
import sys, numpy as np
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from features import load_raw, de_windows, provided_de, corr_temporal, FS
from common import clip_table, CFG
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import uniform_filter1d
clips = clip_table()
for sess in sys.argv[1:]:
    x = load_raw(sess)
    sos = [butter(4, [lo, hi], btype="band", fs=FS, output="sos") for lo, hi in CFG["bands"].values()]
    xb = [sosfiltfilt(s, x, axis=-1) for s in sos]
    ptr, pte = provided_de(sess)
    lens = list(clips.duree_s[:12]); lens[0] = len(ptr) - sum(lens[1:])
    prov = np.split(ptr, np.cumsum(lens)[:-1]) + np.split(pte, np.cumsum(clips.duree_s[12:])[:-1])
    out = []
    for c, p in zip(clips.itertuples(), prov):
        p = p.reshape(len(p), -1); best = None
        for sh in range(-30, 31):
            st = (c.start_s + sh) * FS
            if st < 0: continue
            o = de_windows(xb, st, len(p)).reshape(len(p), -1)
            o = uniform_filter1d(o, 20, axis=0, mode="nearest")
            r = corr_temporal(o, p)
            if best is None or r > best[1]: best = (sh, r)
            if sh == 0: r0 = r
        out.append((c.position, c.start_s, best[0], round(best[1], 3), round(r0, 3)))
    print(sess, out)
