"""Construit et exécute notebooks/01_eda.ipynb (python notebooks/build_eda.py)."""
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

HERE = Path(__file__).resolve().parent
nb = nbf.v4.new_notebook()
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
    md("# 01 — Exploration de SEED-GER (R1 : DE contre ES)\n\n"
       "Ce notebook lit seulement les métadonnées (`German_information.xlsx`), nos features intermédiaires "
       "(`data/interim/`, produites par `src/features.py`) et les contrôles de `results/`. Il ne fait aucun apprentissage."),
    code("import sys; sys.path.insert(0, '../src')\n"
         "import numpy as np, pandas as pd, matplotlib.pyplot as plt\n"
         "from common import clip_table, load_features, BANDS, RESULTS, CFG\n"
         "pd.set_option('display.width', 160)\n"
         "clips = clip_table()\n"
         "meta, arrs = load_features()\n"
         "print(meta.shape, {k: v.shape for k, v in arrs.items()})"),
    md("## 1. Structure du jeu\n8 sujets ; sujets 1–4 : 3 sessions, sujets 5–8 : 2 sessions ; 18 clips par session, "
       "dans le **même ordre** pour tous (vérifié en J1). Positions 1–12 = apprentissage, 13–18 = test."),
    code("clips.assign(split=np.where(clips.position <= 12, 'train', 'test'))"
         "[['position', 'stim', 'film', 'label_clip', 'label', 'start_s', 'duree_s', 'split']]"),
    code("meta.groupby('subject').session.nunique().rename('n_sessions').to_frame().T"),
    md("## 2. Nombre de fenêtres par clip, par classe et par découpage"),
    code("meta['split'] = np.where(meta.position <= 12, 'train', 'test')\n"
         "lab = {0: 'négatif', 1: 'neutre', 2: 'positif'}\n"
         "t = meta[meta.session == '1_1'].groupby(['split', 'label']).size().unstack().rename(columns=lab)\n"
         "t['total'] = t.sum(axis=1); t"),
    code("fig, ax = plt.subplots(figsize=(9, 2.8))\n"
         "c = clips.assign(color=clips.label.map({0: '#f47230', 1: '#8a8a8a', 2: '#257de0'}))\n"
         "ax.bar(c.position, c.duree_s, color=c.color, edgecolor='white', linewidth=2)\n"
         "ax.axvline(12.5, color='k', ls=':'); ax.text(12.6, 400, 'test →', fontsize=8)\n"
         "ax.set_xlabel('Position du clip'); ax.set_ylabel('Fenêtres de 1 s')\n"
         "ax.set_title('Durée des clips (orange : négatif, gris : neutre, bleu : positif)', loc='left', fontsize=10)\n"
         "ax.spines[['top', 'right']].set_visible(False); plt.show()"),
    md("**Déséquilibre** : en test, 472 / 353 / 275 fenêtres (négatif / neutre / positif). La classe majoritaire "
       "donne donc 42,9 % d'accuracy : c'est pourquoi l'accuracy **équilibrée** est la métrique principale "
       "(hasard = 33,3 %)."),
    md("## 3. Individu statistique\n"
       "- Une **fenêtre** de 1 s est l'observation donnée au classifieur (≈ 3 514 par session, 70 280 au total).\n"
       "- Les fenêtres d'un même clip ne sont **pas indépendantes** : même film, même label, signal continu ; "
       "après lissage elles sont presque identiques d'une seconde à l'autre (autocorrélation ci-dessous).\n"
       "- Il n'y a que **12 clips d'apprentissage et 6 de test par session** : l'information indépendante "
       "sur l'émotion se compte en clips, pas en fenêtres. L'unité de l'incertitude est le **sujet** (n = 8)."),
    code("from common import smooth\n"
         "m = meta.session == '1_1'\n"
         "X = arrs['de'][m.to_numpy()].reshape(m.sum(), -1)\n"
         "ac = lambda Z: np.mean([np.corrcoef(Z[:-1, j], Z[1:, j])[0, 1] for j in range(Z.shape[1])])\n"
         "uid = meta.clip_uid[m].to_numpy()\n"
         "for sm in ['none', 'movavg', 'lds']:\n"
         "    print(f'autocorrélation (décalage 1 fenêtre), DE 1_1, {sm:6s}: {ac(smooth(X, uid, sm)):.3f}')"),
    md("## 4. Nature et validité des labels\n"
       "- Le label est celui **du clip**, fixé à l'avance par les auteurs (base FilmStim, d'après l'Excel), "
       "et non une auto-évaluation du sujet. Les colonnes *arousal* et *PA / NA (PANAS)* de l'Excel sont **vides** : "
       "on ne peut pas vérifier que l'émotion visée a bien été ressentie.\n"
       "- Le label est **constant sur tout le clip**, alors que l'émotion varie dans le temps. Duan et al. ne gardaient "
       "que les instants signalés par le volant à pression ; ce signal n'existe pas dans SEED-GER.\n"
       "- **Ordre fixe** : le test correspond toujours aux 6 mêmes films, à la fin de la séance. La classe est donc en "
       "partie confondue avec le temps et avec l'identité du film."),
    code("pd.read_excel('../' + CFG['paths']['info_xlsx'], sheet_name='German_exp_info', nrows=20)"
         ".iloc[:, [0, 2, 3, 4, 5]].head(6)"),
    md("## 5. Dérive temporelle (confusion classe / temps)\n"
       "DE γ moyenne sur les 62 voies le long de la session 1_1 : on regarde si le niveau change lentement au cours "
       "de la séance, indépendamment du label."),
    code("g = meta[m].assign(gde=arrs['de'][m.to_numpy(), 4, :].mean(1))\n"
         "fig, ax = plt.subplots(figsize=(9, 2.8))\n"
         "colors = {0: '#f47230', 1: '#8a8a8a', 2: '#257de0'}\n"
         "for l, d in g.groupby('label'):\n"
         "    ax.scatter(d.t_start_s, d.gde, s=1, color=colors[l], label=lab[l])\n"
         "ax.axvline(clips.start_s[12], color='k', ls=':')\n"
         "ax.set_xlabel('Temps dans la séance (s)'); ax.set_ylabel('DE γ moyenne')\n"
         "ax.legend(markerscale=8, frameon=False, ncol=3); ax.spines[['top', 'right']].set_visible(False); plt.show()"),
    md("## 6. Distributions DE et ES\n"
       "ES est une puissance (positive, très asymétrique) ; DE est logarithmique (≈ symétrique). "
       "Cette différence d'échelle compte pour un classifieur linéaire après standardisation."),
    code("fig, axes = plt.subplots(1, 2, figsize=(9, 2.6))\n"
         "ch = 0\n"
         "axes[0].hist(arrs['es'][:, 4, ch], bins=100, color='#f47230'); axes[0].set_title('ES γ, FP1 (µV²)', loc='left', fontsize=9)\n"
         "axes[1].hist(arrs['de'][:, 4, ch], bins=100, color='#257de0'); axes[1].set_title('DE γ, FP1', loc='left', fontsize=9)\n"
         "for a in axes: a.spines[['top', 'right']].set_visible(False)\n"
         "from scipy.stats import skew\n"
         "print('asymétrie ES γ :', round(skew(arrs['es'][:, 4, ch]), 2), '| DE γ :', round(skew(arrs['de'][:, 4, ch]), 2))\n"
         "plt.show()"),
    md("## 7. Notre DE contre la DE fournie\n"
       "La DE fournie est lissée (≈ 20 s, clip par clip). On la compare à **notre DE lissée par moyenne glissante de 20 s** "
       "(`results/j2_qc_de.csv`, produit par `src/features.py`)."),
    code("qd = pd.read_csv(RESULTS / 'j2_qc_de.csv'); qa = pd.read_csv(RESULTS / 'j2_qc_alignment.csv')\n"
         "print(qd[['corr_temporelle', 'corr_spatiale']].describe().round(3))\n"
         "print('Premier clip : 4 fenêtres en moins dans la DE fournie ; décalage retenu =', qd[qd.position == 1].offset_retenu.unique())"),
    code("qa.pivot(index='session', columns='stim', values=['best_shift_s', 'corr_best', 'corr_shift0']).round(3)"),
    md("**Lecture** : la corrélation spatiale (profil des 310 variables dans une fenêtre) est élevée (≈ 0,8), donc c'est "
       "la même grandeur ; la corrélation temporelle est modérée (≈ 0,5), car les lissages diffèrent (LDS des auteurs "
       "contre notre moyenne glissante) ainsi que les estimateurs (filtrage, référence). Voir `reports/ecarts.md` pour la "
       "discussion de l'alignement."),
]
nb["cells"] = cells
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
NotebookClient(nb, timeout=900, kernel_name="python3", resources={"metadata": {"path": str(HERE)}}).execute()
nbf.write(nb, HERE / "01_eda.ipynb")
print("notebooks/01_eda.ipynb écrit et exécuté")
