# R1 — DE contre énergie spectrale (Duan et al. 2013) sur SEED-GER

Réplication conceptuelle de *Differential Entropy Feature for EEG-based Emotion Classification*
(Duan, Zhu & Lu, IEEE NER 2013) sur le jeu **SEED-GER** (8 sujets, 20 sessions, 3 classes).
ECUE DMI-BCI, EPISEN — HAMDI Hajer, GASSI Oumaima, AKDEN Eda.

**Question** : l'entropie différentielle (DE) classe-t-elle mieux l'émotion que l'énergie spectrale (ES), et la bande γ
est-elle la meilleure ? Résultat visé : Tableau II, ligne *Ave.* (DE 84,22 % contre ES 76,56 %).

| Document | Contenu |
|---|---|
| [reports/carte.md](reports/carte.md) | Carte de reproductibilité (J1) |
| [reports/protocole.md](reports/protocole.md) | Protocole écrit avant le code (+ journal des modifications) |
| [reports/ecarts.md](reports/ecarts.md) | Tableau article contre reproduction et écarts expliqués (J3) |
| [reports/faiblesse.md](reports/faiblesse.md) | Faiblesses testées : réglage sur le test, découpage par fenêtres (J4a) |
| [reports/extension.md](reports/extension.md) | Extension pré-enregistrée : DE, log(ES), ES (J4b) |
| [reports/extension2.md](reports/extension2.md) | Extension 2 pré-enregistrée : fonctions de ES, de exp(z) aux rangs (J5b) |
| [reports/extension2_resultats.md](reports/extension2_resultats.md) | Résultats et verdict de l'extension 2 |
| [reports/relecture.md](reports/relecture.md) | Grille de relecture pour l'autre groupe |
| [reports/rapport.md](reports/rapport.md) | Rapport final |
| [reports/journal.md](reports/journal.md) | Journal de bord : calculs, incidents, décisions |

## Installation (Windows, Python 3.12)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```
Placer les données comme indiqué dans [data/README.md](data/README.md) (non versionnées).
Toutes les commandes ci-dessous se lancent **depuis la racine du dépôt** avec `.venv\Scripts\python`.

## Régénérer tableaux et figures depuis `results/` (sans réentraînement, ≈ 35 s au total)

| Sortie | Commande |
|---|---|
| **Tableau principal** (article contre reproduction) | `.venv\Scripts\python src\analysis.py main` |
| Tous les tableaux (`results/tables/`) | `.venv\Scripts\python src\analysis.py` |
| Tableaux de la faiblesse (J4a) | `.venv\Scripts\python src\faiblesse.py` |
| Tableau de l'extension (J4b) | `.venv\Scripts\python src\extension.py --analyse` |
| Toutes les figures (`figures/`) | `.venv\Scripts\python src\figures.py all` |
| Échelle de baselines | `.venv\Scripts\python src\figures.py ladder` |
| DE contre ES par bande | `.venv\Scripts\python src\figures.py bands` |
| Comparaison appariée par sujet | `.venv\Scripts\python src\figures.py paired` |
| Effet du lissage | `.venv\Scripts\python src\figures.py smoothing` |
| Contrôles de qualité | `.venv\Scripts\python src\figures.py qc` |
| Faiblesses (gain artificiel) | `.venv\Scripts\python src\figures.py leakage` |
| Extension | `.venv\Scripts\python src\figures.py extension` |
| Extension 2 : tableau, contrôle et verdict (`results/extension2/tableau.md`) | `.venv\Scripts\python src\extension2.py --analyse` |
| Extension 2 : figure (`figures/extension2.png`) | `.venv\Scripts\python src\extension2.py --figure` |
| Notebook d'exploration (EDA) | `.venv\Scripts\python notebooks\build_eda.py` (lit `data/interim/`, donc les données) |

## Tout relancer depuis les données brutes (≈ 12 h mesurées sur un i5-1155G7 à 4 cœurs)

```powershell
.venv\Scripts\python src\run_all.py                  # tout, depuis les .cnt
.venv\Scripts\python src\run_all.py --skip-features  # si data/interim/ existe déjà
```
Ce script enchaîne (durées mesurées, `results/timings.csv`) :
1. `src/features.py --sessions all` : DE et ES depuis les 20 `.cnt` vers `data/interim/` (≈ 13 min) ;
2. `src/experiments.py ladder` (≈ 1 h 38), `intra` (≈ 1 h 44), `windowsplit` (≈ 1 h 07), `inter` (≈ 6 h 18, dont
   3 h 48 pour ES toutes bandes sans lissage) ;
3. `src/extension.py` (≈ 1 h 30) ;
4. `src/analysis.py`, `src/faiblesse.py`, `src/extension.py --analyse`, `src/figures.py all` ;
5. `notebooks/build_eda.py` (exécute `notebooks/01_eda.ipynb`).

**Reprise** : chaque session ou pli terminé est enregistré dans `results/partial/` (hors Git). Après une coupure,
relancer la même commande : ce qui est déjà calculé est sauté, et la progression s'affiche dans le terminal.
Pour tout recalculer, supprimer `results/partial/`.

**Extension 2** (pas incluse dans `run_all.py`, à lancer après les features ; ≈ 3 h 10 mesurées : intra-séance
≈ 28 min, inter-sujets ≈ 2 h 39, dont 74 min pour exp(z)) :
```powershell
$env:PYTHONIOENCODING = "utf-8"   # nécessaire si la sortie est redirigée vers un fichier
.venv\Scripts\python src\extension2.py --sessions 1_1   # test sur une session (≈ 2 min 20)
.venv\Scripts\python src\extension2.py                  # tout (reprise via results/partial/extension2_*)
```
Sorties dans `results/extension2/` (CSV bruts, prédictions, `timings.csv`, `tableau.md`).

Pour tester une étape sur une seule session : `--sessions 1_1` (features, ladder, intra, windowsplit, extension).

## Organisation

```
configs/r1.yaml     tous les paramètres (bandes, grilles, graine = 0, découpages)
src/                features, expériences, analyses, figures, contrôles J1
notebooks/          01_eda.ipynb (exploration) + build_eda.py
results/            résultats bruts (CSV par session × modèle × feature × bande × lissage × hyperparamètre),
                    prédictions (preds_*.npz), tables/, timings.csv, contrôles de qualité,
                    extension2/ (extension 2)
figures/            PNG du rapport
reports/            carte, protocole, écarts, faiblesse, extension, extension 2, relecture, rapport
```

## Reproductibilité
- Graine unique `seed: 0` (`configs/r1.yaml`) : validations internes, `LinearSVC`, découpage par fenêtres, bootstrap.
  Les découpages intra-séance et inter-sujets sont déterministes.
- Versions exactes : `requirements.txt`. Temps mesurés : `results/timings.csv`.
- Les données et les PDF des articles ne sont jamais versionnés (`.gitignore`).
