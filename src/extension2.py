"""J5b — Extension 2 pré-enregistrée (reports/extension2.md) : le gain de DE vient-il de la compression de ES ?

Sept fonctions de ES, de la plus dilatante à la plus compressive : exp(z écrêté), ES², ES, √ES, log(ES), DE, rangs.
Toutes bandes, LDS, StandardScaler + LinearSVC, C par validation interne ; intra-séance (clips) et inter-sujets
(LeaveOneGroupOut). Réutilise le code existant par import, sans le modifier, et les features de data/interim/.

Usage :
    python src/extension2.py --sessions 1_1   # test chronométré sur une session (intra seulement)
    python src/extension2.py                  # tous les calculs (intra puis inter), reprise automatique
    python src/extension2.py --analyse        # tableau, contrôle de cohérence et verdict (sans calcul)
    python src/extension2.py --figure         # figures/extension2.png (sans calcul)

Reprise : results/partial/extension2_intra*/ et extension2_inter/ (une session ou un pli par fichier, sautés s'ils
existent). Sorties : results/extension2/ (CSV bruts, prédictions, timings.csv, tableau.md/.csv, verdict.md).
"""
from __future__ import annotations

import argparse
import csv
import time
import warnings
from contextlib import contextmanager
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import accuracy_score, balanced_accuracy_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, QuantileTransformer, StandardScaler
from sklearn.svm import LinearSVC

from analysis import holm, paired, per_subject
from common import CFG, FIGURES, RESULTS, SEED, build_X, load_features, smooth
from experiments import PARTIAL, by_session, ids_hash, intra_split, log, run_units

OUT = RESULTS / "extension2"
FEATS = ["expz", "es2", "es", "sqrtes", "loges", "de", "rank"]          # ordre de compression croissante
LEVEL = {"expz": 1, "es2": 2, "es": 3, "sqrtes": 4, "loges": 5, "de": 5, "rank": 5}
LABEL = {"expz": "exp(z)", "es2": "ES²", "es": "ES", "sqrtes": "√ES", "loges": "log(ES)", "de": "DE", "rank": "rangs"}
TABLE_ORDER = ["expz", "es2", "es", "sqrtes", "rank", "loges", "de"]   # ordre des lignes demandé pour le tableau
COMPRESSIVE, DILATING = ["sqrtes", "loges", "de", "rank"], ["expz", "es2"]
MARGIN = 0.02
EXT1 = {("intra", "es"): 52.9, ("intra", "loges"): 56.5, ("intra", "de"): 57.1,
        ("inter", "es"): 35.2, ("inter", "loges"): 41.2, ("inter", "de"): 41.0}   # extension 1, % (contrôle)
SVC = CFG["models"]["linsvc"]


# ---------------------------------------------------------------- features et modèle
def base_X(arrs: dict, meta: pd.DataFrame, feat: str) -> np.ndarray:
    """Matrice (n, 310) toutes bandes, LDS clip par clip. √ES, ES², log(ES) : fonction AVANT le lissage (valeur par
    valeur, rien n'est appris). exp et rangs : ES lissée ici, la transformation apprise est dans le Pipeline."""
    if feat in ("es", "loges", "de"):
        return build_X(arrs, meta, feat, "total", "lds")       # code de l'extension 1, inchangé
    if feat in ("expz", "rank"):
        return build_X(arrs, meta, "es", "total", "lds")
    A = {"sqrtes": np.sqrt, "es2": np.square}[feat](arrs["es"])
    return smooth(A.reshape(len(A), -1), meta.clip_uid.to_numpy(), "lds")


def clipped_exp(Z):
    return np.exp(np.clip(Z, -5.0, 5.0))


def make2(feat: str, C: float):
    """Pipeline ajusté sur le train seulement (z-score, écrêtage, quantiles compris)."""
    svc = LinearSVC(C=C, dual=False, max_iter=SVC["max_iter"], random_state=SEED)
    if feat == "expz":
        return make_pipeline(StandardScaler(), FunctionTransformer(clipped_exp), StandardScaler(), svc)
    if feat == "rank":
        qt = QuantileTransformer(n_quantiles=1000, output_distribution="uniform", subsample=None, random_state=SEED)
        return make_pipeline(qt, StandardScaler(), svc)
    return make_pipeline(StandardScaler(), svc)                # identique à experiments.make("linsvc")


def evaluate2(feat, X, y, tr, te, inner, grid):
    """Même logique que experiments.evaluate : score interne et de test pour chaque C, sélection sur l'interne."""
    rows, preds = [], {}
    for C in grid:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always", ConvergenceWarning)
            ib, ia = [], []
            for itr, iva in inner:
                yp = make2(feat, C).fit(X[itr], y[itr]).predict(X[iva])
                ib.append(balanced_accuracy_score(y[iva], yp))
                ia.append(accuracy_score(y[iva], yp))
            yp = make2(feat, C).fit(X[tr], y[tr]).predict(X[te])
            conv = not any(issubclass(x.category, ConvergenceWarning) for x in w)
        rows.append(dict(model="linsvc", param=str(C), inner_bal_acc=np.mean(ib), inner_acc=np.mean(ia),
                         test_bal_acc=balanced_accuracy_score(y[te], yp), test_acc=accuracy_score(y[te], yp),
                         n_train=len(tr), n_test=len(te), test_ids=ids_hash(te), converged=conv))
        preds[str(C)] = yp.astype(np.int8)
    best = int(np.argmax([r["inner_bal_acc"] for r in rows]))   # premier max = C le plus petit
    for i, r in enumerate(rows):
        r["selected"] = i == best
    return rows, preds[rows[best]["param"]]


def check_disjoint(groups: np.ndarray, tr, te, inner) -> None:
    """Anti-fuite : aucun groupe (clip ou sujet) commun entre train et test, ni entre plis internes."""
    assert len(tr) and len(te) and not set(tr) & set(te)
    assert not set(groups[tr]) & set(groups[te]), "fuite : groupe présent en train et en test"
    trs = set(tr)
    for a, b in inner:
        assert set(a) <= trs and set(b) <= trs, "pli interne hors du train"
        assert not set(groups[a]) & set(groups[b]), "fuite : groupe commun entre plis internes"


# ---------------------------------------------------------------- unités de calcul
def run_intra_session(meta, arrs):
    tr, te, inner = intra_split(meta)
    check_disjoint(meta.clip_uid.to_numpy(), tr, te, inner)
    y = meta.label.to_numpy()
    sess = meta.session.iloc[0]
    rows, preds = [], {}
    for feat in FEATS:
        X = base_X(arrs, meta, feat)
        assert np.isfinite(X).all()
        r, p = evaluate2(feat, X, y, tr, te, inner, SVC["C"])
        for x in r:
            x.update(split="intra", unit=sess, subject=int(meta.subject.iloc[0]), session=sess,
                     feature=feat, band="total", smoothing="lds")
        rows += r
        preds[f"{sess}|linsvc|{feat}|total|lds"] = p
    preds[f"{sess}|test_index"] = meta.index.to_numpy()[te]
    return rows, preds


def run_inter_fold(X, y, subj, win, s_test, feat):
    tr_all = np.where(subj != s_test)[0]
    te = np.where(subj == s_test)[0]
    tr = tr_all[win[tr_all] % CFG["split"]["inter_train_stride"] == 0]
    gkf = GroupKFold(n_splits=CFG["split"]["inter_inner_folds"])
    inner = [(tr[a], tr[b]) for a, b in gkf.split(tr, groups=subj[tr])]
    check_disjoint(subj, tr, te, inner)
    rows, p = evaluate2(feat, X, y, tr, te, inner, SVC["C_inter"])
    for x in rows:
        x.update(split="inter", unit=f"S{s_test}", subject=int(s_test), session="all",
                 feature=feat, band="total", smoothing="lds")
    return rows, {f"S{s_test}|linsvc|{feat}|total|lds": p, f"S{s_test}|test_index": te}


# ---------------------------------------------------------------- orchestration
@contextmanager
def timed2(step: str, detail: str = ""):
    """Comme common.timed, mais écrit dans results/extension2/timings.csv (results/timings.csv n'est pas modifié)."""
    t = time.perf_counter()
    yield
    dt = time.perf_counter() - t
    f = OUT / "timings.csv"
    new = not f.exists()
    with open(f, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["step", "detail", "seconds", "date"])
        w.writerow([step, detail, round(dt, 2), time.strftime("%Y-%m-%d %H:%M:%S")])
    log(f"[temps] {step} {detail}: {dt / 60:.1f} min")


def assemble2(name: str, keys: list, out: str) -> pd.DataFrame:
    d = PARTIAL / name
    missing = [k for k in keys if not (d / f"{k}.csv").exists()]
    assert not missing, f"unités manquantes : {missing}"
    df = pd.concat([pd.read_csv(d / f"{k}.csv") for k in keys], ignore_index=True)
    preds = {}
    for k in keys:
        with np.load(d / f"{k}.npz", allow_pickle=False) as z:
            preds.update({n: z[n] for n in z.files})
    df.to_csv(OUT / f"{out}.csv", index=False)
    np.savez_compressed(OUT / f"preds_{out}.npz", **preds)
    # mêmes fenêtres de test pour les 7 features dans chaque unité
    assert (df.groupby("unit").test_ids.nunique() == 1).all()
    assert (df[df.selected].groupby("unit").feature.nunique() == len(FEATS)).all()
    log(f"{out} : {len(keys)} unités assemblées -> results/extension2/{out}.csv")
    return df


def quick_summary(df):
    s = per_subject(df, keys=("split", "feature")).groupby(["split", "feature"]).test_bal_acc.agg(["mean", "std"])
    print((100 * s).round(1).to_string(), flush=True)


def compute(sessions):
    OUT.mkdir(parents=True, exist_ok=True)
    suffix = "" if sessions is None else "_test_" + "_".join(sessions)
    meta, arrs = load_features(sessions)
    tasks = [(m.session.iloc[0], run_intra_session, m, a) for m, a, _ in by_session(meta, arrs)]
    with timed2("extension2_intra", "all" if sessions is None else ",".join(sessions)):
        run_units("extension2_intra" + suffix, tasks, label="session")
    intra = assemble2("extension2_intra" + suffix, [t[0] for t in tasks], "intra" + suffix)
    quick_summary(intra)
    if sessions is not None:
        return
    y, subj, win = meta.label.to_numpy(), meta.subject.to_numpy(), meta.win.to_numpy()
    subjects = sorted(np.unique(subj))
    name, allkeys = "extension2_inter", []
    for i, feat in enumerate(FEATS, 1):
        keys = [(f"{feat}_S{s}", s) for s in subjects]
        allkeys += [k for k, _ in keys]
        if all((PARTIAL / name / f"{k}.csv").exists() for k, _ in keys):
            log(f"{name} : feature {i}/{len(FEATS)} {feat} déjà calculée")
            continue
        log(f"{name} : feature {i}/{len(FEATS)} {feat}")
        with timed2("extension2_inter", feat):
            X = base_X(arrs, meta, feat)
            assert np.isfinite(X).all()
            run_units(name, [(k, run_inter_fold, X, y, subj, win, s, feat) for k, s in keys], label="pli")
    inter = assemble2(name, allkeys, "inter")
    quick_summary(inter)


# ---------------------------------------------------------------- analyse
def trend(ps: pd.DataFrame) -> dict:
    """ρ de Spearman par sujet entre niveau de compression et score, puis Wilcoxon exact contre 0."""
    lev = [LEVEL[f] for f in FEATS]
    rhos = np.array([spearmanr(lev, ps.loc[s, FEATS].to_numpy()).statistic for s in ps.index])
    rhos = np.nan_to_num(rhos)                                   # score constant -> pas de tendance
    p = wilcoxon(rhos, method="exact").pvalue if np.any(rhos != 0) else 1.0
    return dict(rho_mean=rhos.mean(), p=p, n_pos=int((rhos > 0).sum()), rhos=rhos)


def verdict(comp: dict, tr: dict, ps: pd.DataFrame) -> tuple[str, dict]:
    c1 = tr["rho_mean"] > 0 and tr["p"] < 0.05
    c2 = any(comp[f]["diff_mean"] > 0 and comp[f]["p_holm"] < 0.05 for f in COMPRESSIVE)
    contrary = ([f for f in COMPRESSIVE if comp[f]["diff_mean"] < 0 and comp[f]["p_holm"] < 0.05]
                + [f for f in DILATING if comp[f]["diff_mean"] > 0 and comp[f]["p_holm"] < 0.05])
    gaps = {f"{a}-{b}": (ps[a] - ps[b]).mean() for a, b in combinations(["loges", "de", "rank"], 2)}
    c4 = all(abs(g) <= MARGIN for g in gaps.values())
    detail = dict(c1_tendance=c1, c2_compressive_bat_ES=c2, c3_aucun_contraire=not contrary, contraires=contrary,
                  c4_equivalence=c4, ecarts_paires=gaps)
    if tr["rho_mean"] <= 0 or contrary:
        return "H_comp CONTREDITE", detail
    if c1 and c2 and c4:
        return "H_comp SOUTENUE", detail
    return "NON CONCLUANTE", detail


def analyse():
    df = pd.concat([pd.read_csv(OUT / "intra.csv"), pd.read_csv(OUT / "inter.csv")], ignore_index=True)
    table, lines = {}, []
    for split in ("intra", "inter"):
        ps = per_subject(df[df.split == split], keys=("feature",)).pivot(index="subject", columns="feature",
                                                                        values="test_bal_acc")
        others = [f for f in FEATS if f != "es"]
        comp = {f: paired(ps[f].to_numpy(), ps["es"].to_numpy()) for f in others}
        for f, ph in zip(others, holm([comp[f]["p_wilcoxon"] for f in others])):
            comp[f]["p_holm"] = ph
        tr = trend(ps)
        v, det = verdict(comp, tr, ps)
        for f in TABLE_ORDER:
            t = table.setdefault(f, {"feature": LABEL[f], "niveau": LEVEL[f]})
            t[f"{split}_score"] = f"{100 * ps[f].mean():.1f} ± {100 * ps[f].std():.1f}"
            if f == "es":
                t.update({f"{split}_delta": "réf.", f"{split}_ic95": "", f"{split}_gagnants": "",
                          f"{split}_p": "", f"{split}_p_holm": ""})
            else:
                c = comp[f]
                t.update({f"{split}_delta": f"{100 * c['diff_mean']:+.1f}",
                          f"{split}_ic95": f"[{100 * c['ci_low']:.1f} ; {100 * c['ci_high']:.1f}]",
                          f"{split}_gagnants": f"{c['n_pos']}/8", f"{split}_p": f"{c['p_wilcoxon']:.3f}",
                          f"{split}_p_holm": f"{c['p_holm']:.3f}"})
        # contrôle de cohérence avec l'extension 1 (à 0,1 point)
        ctrl = []
        for f in ("es", "loges", "de"):
            got = round(100 * ps[f].mean(), 1)
            ok = abs(got - EXT1[(split, f)]) <= 0.1 + 1e-9
            ctrl.append(f"{LABEL[f]} {got} (attendu {EXT1[(split, f)]}) {'OK' if ok else 'ÉCART'}")
        formal = "règle formelle" if split == "intra" else "à titre indicatif"
        lines += [f"### {'Intra-séance' if split == 'intra' else 'Inter-sujets'} ({formal})", "",
                  f"- Contrôle extension 1 : {' ; '.join(ctrl)}",
                  f"- Tendance : ρ moyen = {tr['rho_mean']:+.2f} (ρ > 0 chez {tr['n_pos']}/8 sujets), "
                  f"Wilcoxon p = {tr['p']:.4f} ; ρ par sujet : {np.round(tr['rhos'], 2).tolist()}",
                  f"- (1) tendance significative : {det['c1_tendance']} ; (2) une feature compressive bat ES "
                  f"(p_Holm < 0,05) : {det['c2_compressive_bat_ES']} ; (3) aucun résultat contraire : "
                  f"{det['c3_aucun_contraire']} {det['contraires'] or ''} ; (4) log(ES), DE, rangs à ±2 points : "
                  f"{det['c4_equivalence']} ("
                  + ", ".join(f"{k} {100 * g:+.1f}" for k, g in det["ecarts_paires"].items()) + ")",
                  f"- **Verdict : {v}**", ""]
        conv = df[(df.split == split) & df.selected].groupby("feature").converged.mean()
        lines.insert(len(lines) - 1, "- Part des modèles retenus ayant convergé : "
                     + ", ".join(f"{LABEL[f]} {100 * conv[f]:.0f} %" for f in FEATS))
    t = pd.DataFrame(table.values())
    t.to_csv(OUT / "tableau.csv", index=False)
    cols = ["feature", "intra_score", "intra_delta", "intra_ic95", "intra_gagnants", "intra_p_holm",
            "inter_score", "inter_delta", "inter_ic95", "inter_gagnants", "inter_p_holm"]
    head = ["Feature", "Intra : score", "Δ vs ES", "IC 95 %", "Sujets > ES", "p Holm",
            "Inter : score", "Δ vs ES", "IC 95 %", "Sujets > ES", "p Holm"]
    md = ("Extension 2 — fonctions de ES (toutes bandes, LDS, SVM linéaire). Accuracy équilibrée en % "
          "(moyenne ± é.-t. sur 8 sujets) ; Δ = feature − ES en points (IC 95 % bootstrap) ; "
          "p de Wilcoxon exact corrigé par Holm sur 6 comparaisons, par découpage.\n\n"
          + t[cols].set_axis(head, axis=1).to_markdown(index=False) + "\n\n" + "\n".join(lines))
    (OUT / "tableau.md").write_text(md, encoding="utf-8")
    print(md)


# ---------------------------------------------------------------- figure
def figure():
    from figures import COL, GRID, TXT2, chance, dots_bars, plt, save
    col = {**COL, "expz": "#5e5e5e", "es2": "#5e5e5e", "sqrtes": "#5e5e5e", "rank": "#5e5e5e"}
    df = pd.concat([pd.read_csv(OUT / "intra.csv"), pd.read_csv(OUT / "inter.csv")], ignore_index=True)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.8), sharey=True)
    for ax, split, title in zip(axes, ["intra", "inter"], ["Intra-séance (analyse principale)",
                                                           "Inter-sujets (indicatif)"]):
        ps = per_subject(df[df.split == split], keys=("feature",))
        for i, feat in enumerate(FEATS):
            dots_bars(ax, i, ps[ps.feature == feat].test_bal_acc, col[feat], None, width=0.6)
        g = 100 * ps.pivot(index="subject", columns="feature", values="test_bal_acc")[FEATS]
        for _, r in g.iterrows():
            ax.plot(range(len(FEATS)), r.to_numpy(), color=GRID, lw=0.8, zorder=1)
        ax.set_xticks(range(len(FEATS)), [LABEL[f] for f in FEATS])
        ax.set_ylim(0, 100)
        chance(ax)
        ax.set_title(title, loc="left", fontsize=10)
        ax.annotate("", xy=(len(FEATS) - 0.6, -0.17), xytext=(-0.4, -0.17), xycoords=("data", "axes fraction"),
                    arrowprops=dict(arrowstyle="->", color=TXT2, lw=0.8))
        ax.text(len(FEATS) / 2 - 0.5, -0.24, "compression des grandes valeurs croissante", ha="center",
                va="top", color=TXT2, fontsize=8, transform=ax.get_xaxis_transform())
    axes[0].set_ylabel("Accuracy équilibrée (%)")
    fig.suptitle("Extension 2 — le gain de DE vient-il de la compression de ES ? (toutes bandes, LDS, 8 sujets)",
                 x=0.01, y=0.99, ha="left", fontsize=10)
    fig.subplots_adjust(top=0.82, bottom=0.24, wspace=0.08)
    save(fig, "extension2")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sessions", default="all")
    ap.add_argument("--analyse", action="store_true")
    ap.add_argument("--figure", action="store_true")
    a = ap.parse_args()
    if a.analyse:
        analyse()
    elif a.figure:
        figure()
    else:
        compute(None if a.sessions == "all" else a.sessions.split(","))
