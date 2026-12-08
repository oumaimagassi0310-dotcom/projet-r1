# Grille de relecture croisée — Projet R1 (DE contre ES, SEED-GER)

*À remplir par le groupe relecteur. Pour chaque ligne : **OK** / **À revoir** / **Non vérifiable**, avec
la preuve consultée (fichier, ligne, figure) et un commentaire. Les documents à lire sont
`reports/carte.md`, `reports/protocole.md`, `reports/faiblesse.md` et `reports/extension.md`, ainsi que
le code de `src/`.*

**Groupe relecteur :** ……………………  **Date :** …………  **Commit relu :** `git rev-parse --short HEAD` = …………

## A. Question et données

| # | Point à vérifier | Où regarder | Verdict | Commentaire |
|---|---|---|---|---|
| A1 | La question et les hypothèses (H1, H2) sont formulées **avant** les résultats (date du commit du protocole antérieure aux résultats). | `git log -- reports/protocole.md results/` | | |
| A2 | Le résultat de l'article visé est précis (Tableau II, ligne *Ave.*, colonnes, valeurs). | `carte.md` §1 | | |
| A3 | Les différences entre l'article et SEED-GER (2 classes contre 3, 6 contre 8 sujets, capteur de pression, artefacts) sont listées. | `carte.md` §3, `ecarts.md` | | |
| A4 | Les exclusions (stimuli 2 et 19, voies M1, M2, VEO, HEO) sont tracées ; aucune autre exclusion n'est cachée. | `protocole.md` §2, `src/common.py` | | |
| A5 | L'unité d'indépendance (clip, sujet) et l'unité de l'incertitude (sujet, n = 8) sont justifiées. | `protocole.md` §3 | | |

## B. Découpage et fuites

| # | Point à vérifier | Où regarder | Verdict | Commentaire |
|---|---|---|---|---|
| B1 | Intra-séance : aucune fenêtre d'un clip de test (positions 13–18) n'est dans l'apprentissage. Une assertion le vérifie. | `src/experiments.py` `intra_split` | | |
| B2 | Inter-sujets : aucune session du sujet de test n'est dans l'apprentissage ni dans la validation interne. | `run_inter_fold` | | |
| B3 | La validation interne est groupée par clip (intra) ou par sujet (inter), jamais par fenêtre. | `intra_split`, `run_inter_fold` | | |
| B4 | `StandardScaler` et modèle sont dans un `Pipeline`, ajustés sur l'apprentissage du pli seulement. | `make()` | | |
| B5 | Le lissage (moyenne glissante, LDS) est appliqué clip par clip, avec des paramètres fixés à l'avance, sans rien apprendre ; il ne traverse aucune frontière de clip. | `src/common.py` `smooth` | | |
| B6 | Le choix des hyperparamètres (C, k, γ) utilise **uniquement** `inner_bal_acc` ; le score de test n'intervient pas dans la colonne `selected`. | `evaluate()` | | |
| B7 | Les features (filtrage, DE, ES) n'utilisent aucune statistique apprise sur les données ni aucun label. | `src/features.py` | | |
| B8 | Tous les modèles et toutes les features d'une même unité sont testés sur les mêmes fenêtres (`test_ids` identique, assertion). | `exp_intra`, `results/*.csv` | | |
| B9 | Une source de fuite ou de confusion non traitée par le groupe ? (ordre fixe des clips, même film pour tous les sujets, dérive temporelle…) | — | | |

## C. Analyse statistique

| # | Point à vérifier | Où regarder | Verdict | Commentaire |
|---|---|---|---|---|
| C1 | Les résultats sont agrégés session → sujet → moyenne ± écart-type sur 8 sujets (pas sur les fenêtres). | `src/analysis.py` `per_subject` | | |
| C2 | La métrique principale (accuracy équilibrée) est adaptée au déséquilibre des classes ; l'accuracy est aussi rapportée. | tableaux | | |
| C3 | Le test DE/ES est apparié (Wilcoxon sur les 8 sujets) ; un seul test principal (H1) ; correction de Holm pour les analyses exploratoires. | `table_de_vs_es` | | |
| C4 | Les conclusions respectent la règle fixée (p < 0,05 et sens) et la faible puissance (n = 8) est discutée. | `rapport.md` | | |

## D. Faiblesse et extension

| # | Point à vérifier | Où regarder | Verdict | Commentaire |
|---|---|---|---|---|
| D1 | Le gain artificiel du réglage sur le test et du découpage par fenêtres est mesuré expérimentalement, sur les mêmes sujets. | `faiblesse.md`, `figures/leakage.png` | | |
| D2 | L'extension (hypothèse, modification, référence, métrique, règle de conclusion) est commitée **avant** ses calculs. | `git log -- reports/extension.md results/j4b_*` | | |
| D3 | Le résultat de l'extension est rapporté selon la règle fixée, même s'il est négatif. | `extension.md` | | |

## E. Reproductibilité

| # | Point à vérifier | Où regarder | Verdict | Commentaire |
|---|---|---|---|---|
| E1 | Installation documentée (`.venv`, `requirements.txt` avec versions exactes). | `README.md` | | |
| E2 | Le tableau principal se régénère depuis `results/` en une commande, sans réentraînement : essayer `python src/analysis.py main`. | `README.md` | | |
| E3 | Une figure tirée au sort se régénère en une commande : essayer `python src/figures.py <nom>`. | `README.md` | | |
| E4 | Graines, versions, temps de calcul et exclusions sont notés. | `configs/r1.yaml`, `results/timings.csv`, `rapport.md` annexe | | |
| E5 | Aucune donnée ni aucun PDF d'article n'est versionné : `git ls-files | grep -iE "\.(cnt|pdf)$|^data/"` ne renvoie que `data/README.md` (les `results/preds_*.npz` sont des prédictions, pas des données). | dépôt | | |

## Synthèse du relecteur
- **Problème le plus important trouvé :**
- **Ce qui est convaincant :**
- **Question à poser au groupe lors de la soutenance :**
