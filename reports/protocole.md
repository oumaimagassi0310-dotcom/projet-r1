# Protocole expérimental — R1 « DE contre énergie spectrale » sur SEED-GER

*Rédigé et versionné avant tout code de calcul des features et des modèles (J2). Les paramètres
chiffrés sont dans [`configs/r1.yaml`](../configs/r1.yaml), qui fait foi en cas de doute. Toute
modification ultérieure sera datée et justifiée en fin de document.*

## 1. Question

Sur SEED-GER, l'entropie différentielle (DE) permet-elle de mieux classer l'émotion
(positif / neutre / négatif) que l'énergie spectrale (ES), comme le rapportent Duan et al. (2013,
Tableau II, ligne *Ave.* : DE 84,22 % contre ES 76,56 %, colonne *Total*) ? La bande γ est-elle la
meilleure bande isolée ?

C'est une **réplication conceptuelle** : on compare le **sens de l'effet**, pas la valeur.

**Hypothèses (fixées avant les calculs)**
- **H1 (principale)** : en intra-séance, toutes bandes, avec lissage LDS (le cadre du Tableau II),
  l'accuracy équilibrée moyenne par sujet est plus élevée avec DE qu'avec ES.
- **H2 (secondaire)** : pour DE avec LDS en intra-séance, la bande γ donne la meilleure accuracy
  équilibrée parmi les 5 bandes isolées.
- Toutes les autres comparaisons (autres bandes, autres lissages, inter-sujets, DASM / RASM) sont
  **exploratoires**.

## 2. Données

- SEED-GER, volet allemand (BCMI, SJTU) : 8 sujets, 20 sessions (sujets 1 à 4 : 3 sessions,
  sujets 5 à 8 : 2 sessions), 18 clips utilisés par session (stimuli 2 et 19 exclus par les auteurs).
- EEG brut `.cnt` (Neuroscan, 66 voies, 1000 Hz). On garde les 62 voies EEG de l'Excel, dans
  l'ordre de l'Excel. M1, M2, VEO et HEO sont retirées.
- Horaires des clips : `German_information.xlsx`, mesurés depuis le début de l'enregistrement
  (vérifié en J1 sur `1_1`, et revérifié pour chaque session pendant l'extraction, voir §9).
- Ordre des clips identique pour tous les sujets et toutes les sessions (vérifié en J1).
- Labels : un label par clip (Excel), appliqué à toutes ses fenêtres. Codage des features :
  négatif = 0, neutre = 1, positif = 2.
- La DE fournie par les auteurs (déjà lissée) **ne sert qu'au contrôle de cohérence** de notre DE.
- **Exclusions** : aucune exclusion prévue. Toute exclusion (anomalie de lecture, alignement
  impossible) sera notée dans `results/j2_qc_alignment.csv` et dans le rapport.

## 3. Unité d'observation et unité statistique

- **Observation** : une fenêtre de 1 s sans recouvrement, identifiée par (sujet, session, position
  du clip 1–18, numéro du stimulus, indice de la fenêtre dans le clip, temps de début).
- **Unité d'indépendance** : le **clip** en intra-séance (les fenêtres d'un même clip sont
  fortement corrélées, plus encore après lissage) ; le **sujet** en inter-sujets.
- **Unité statistique pour l'incertitude** : le **sujet** (n = 8). Score par session → moyenne des
  sessions du sujet → moyenne ± écart-type sur les 8 sujets.

## 4. Prétraitement et features (`src/features.py`)

Toutes ces étapes sont **sans apprentissage** : aucun paramètre n'est estimé sur les données.

1. Lecture du `.cnt` avec MNE (`data_format="int32"`, `recompute_n_samples=True`), sélection des
   62 voies, conversion en µV.
2. Sous-échantillonnage à 200 Hz (`raw.resample`, avec son filtre anti-repliement), puis filtre
   passe-bande 1–50 Hz (FIR de MNE, phase nulle) sur l'enregistrement entier.
3. Découpage des 18 clips selon l'Excel : fenêtres de 1 s de `start_s` à `end_s`, d'où
   `durée` fenêtres par clip.
4. Bandes de l'article : δ 1–3, θ 4–7, α 8–13, β 14–30, γ 31–50 Hz.
5. **ES** (§III-B) : pour chaque fenêtre et chaque voie, TFCT à 512 points avec fenêtre de Hanning
   de 1 s (200 échantillons), puis moyenne de |X(f)|² sur les fréquences de la bande. Valeur
   linéaire, sans logarithme.
6. **DE** (Éq. 1, hypothèse gaussienne) : signal filtré dans chaque bande (Butterworth d'ordre 4,
   `sosfiltfilt`, appliqué à l'enregistrement entier), variance σ² dans chaque fenêtre de 1 s, puis
   DE = ½ log(2πeσ²).
   *Choix justifié* : l'article définit DE par l'Éq. 1 et ne dit pas si elle est calculée par la
   TFCT. On prend la définition littérale (variance du signal filtré). ES et DE sont donc deux
   estimateurs indépendants calculés sur les mêmes fenêtres, ce qui permet de tester
   l'équivalence « DE ≈ log ES » annoncée par l'article (extension J4b).
7. **DASM / RASM** (exploratoires) : différence et ratio de DE sur les paires du Tableau I.
   L'article liste 27 paires, mais la paire F7–F8 y figure deux fois (n° 2 et 15), d'où 26 paires
   distinctes (130 variables). Nous utilisons ces 26 paires et signalons le doublon.
8. Sortie : `data/interim/features_<session>.npz` (hors Git), avec `de` et `es` (n_fenêtres × 5 × 62)
   et les identifiants de l'étape 3.

## 5. Lissage temporel (avant le Pipeline, clip par clip)

Trois conditions, comme le Tableau IV de l'article :
- **aucun** ;
- **moyenne glissante** centrée de 20 fenêtres (20 s), bords traités par réplication, **dans chaque clip** ;
- **LDS** : modèle à marche aléatoire (x_t = x_{t−1} + w, y_t = x_t + v) lissé par Kalman puis
  Rauch–Tung–Striebel, avec un rapport **Q/R = 0,01 fixé à l'avance**. Ce rapport donne un gain
  stationnaire de Kalman K ≈ 0,095, soit 2/(20+1), l'équivalent d'une fenêtre de 20 s comme dans
  l'article. L'état initial est la première observation du clip, avec P₀/R = 1. Le lissage est
  **dans chaque clip**.

Le lissage est linéaire et ne dépend d'aucune statistique des données (gains identiques pour toutes
les variables). Il ne franchit jamais la frontière entre deux clips, donc jamais celle entre
apprentissage et test. **Limite assumée** : dans un clip de test, le lissage utilise aussi les
fenêtres *futures* du clip ; c'est un traitement hors ligne, non causal, comme dans l'article.

## 6. Découpages

### 6.1 Intra-séance (principal, comparable à l'article)
Pour chaque session : **12 premiers clips (positions 1–12) en apprentissage, 6 derniers
(positions 13–18) en test**, soit 4 clips par classe en apprentissage et 2 par classe en test,
comme le découpage fourni par les auteurs. Une assertion vérifie que les clips d'apprentissage et
de test sont disjoints.

**Validation interne** (réglage des hyperparamètres, sur l'apprentissage seul) : 4 plis groupés par
clip. Le pli k contient le k-ième clip de chaque classe (dans l'ordre du temps), donc chaque pli
contient exactement un clip par classe. C'est déterministe et équilibré.

### 6.2 Inter-sujets (exploratoire)
`LeaveOneGroupOut` sur les sujets (8 plis). On apprend sur toutes les sessions et tous les clips des
7 autres sujets, et on teste sur toutes les sessions du sujet exclu.
**Validation interne** : `GroupKFold` à 3 plis groupés par sujet, sur les 7 sujets d'apprentissage.
**Contrainte de temps** (mesurée en J2, environ 15 s par ajustement de `LinearSVC` sur 61 000 × 310) :
l'apprentissage, et la validation interne, utilisent **une fenêtre sur 2** de chaque clip. Le test
utilise toutes les fenêtres. Ce choix est fixé ici uniquement d'après le temps de calcul.

## 7. Modèles (`Pipeline` scikit-learn : `StandardScaler` → modèle)

Le `StandardScaler` est ajusté sur l'apprentissage du pli seulement. Les hyperparamètres sont
choisis en maximisant l'**accuracy équilibrée moyenne en validation interne** ; le modèle est
ensuite réajusté sur tout l'apprentissage puis évalué **une seule fois** sur le test.

| Niveau | Modèle | Grille |
|---|---|---|
| 0 | Classe majoritaire (`DummyClassifier`) | — |
| 1 | Régression logistique (L2) | C ∈ {0,001 ; 0,01 ; 0,1 ; 1 ; 10} |
| 2 | kNN (distance euclidienne) | k ∈ {1, 5, 15, 31, 61} |
| 3 | SVM RBF | C ∈ {0,1 ; 1 ; 10}, γ ∈ {0,1 ; 1 ; 10} × `scale` |
| 4 | **SVM linéaire (modèle de l'article)** | C ∈ {0,001 ; 0,01 ; 0,1 ; 1 ; 10} (inter-sujets : sans 10) |

- **Échelle de baselines** (J2) : intra-séance, DE et ES, toutes bandes, sans lissage et avec LDS.
- **Comparaison DE / ES** (J3) : SVM linéaire, intra-séance et inter-sujets, pour
  {δ, θ, α, β, γ, toutes bandes} × {aucun, moyenne glissante, LDS} × {DE, ES}. DASM et RASM :
  intra-séance seulement, avec LDS, toutes bandes et γ.
- Graines : `random_state = 0` partout (`configs/r1.yaml`).

## 8. Métriques, agrégation et tests statistiques

- **Métriques** : accuracy équilibrée (principale, car les clips ont des durées inégales) et
  accuracy (pour comparer à l'article). Elles sont calculées sur toutes les fenêtres de test d'une
  session (intra-séance) ou d'un sujet (inter-sujets).
- **Agrégation** : session → sujet (moyenne des sessions) → moyenne ± écart-type sur 8 sujets.
- **Mêmes exemples de test** : pour une même session (ou un même sujet exclu), tous les modèles et
  toutes les features sont évalués sur exactement les mêmes fenêtres. Une assertion vérifie
  l'égalité des identifiants de test.
- **Test apparié** : Wilcoxon des rangs signés, bilatéral, exact, sur les 8 différences par sujet
  (DE − ES). Avec n = 8, la plus petite valeur p possible est 0,0078.
  - H1 : un seul test (intra, toutes bandes, LDS, accuracy équilibrée), seuil α = 0,05.
  - Exploratoire : valeurs p brutes et ajustées par Holm dans chaque famille (les 6 configurations
    de bande d'un même lissage et d'un même découpage). On rapporte aussi le nombre de sujets où
    DE > ES et la différence moyenne avec un IC à 95 % par bootstrap sur les sujets (10 000 tirages,
    graine 0).
  - H2 : γ contre chacune des 4 autres bandes (DE, LDS, intra), Wilcoxon, Holm sur les 4 tests.
- **Critère de réplication** : le sens est répliqué si DE > ES en moyenne **et** si le test H1 donne
  p < 0,05. Si la moyenne va dans le bon sens mais p ≥ 0,05, on conclut « même sens, non
  significatif avec 8 sujets ».

## 9. Contrôles de qualité

- **Une session d'abord** (`1_1`) pour chaque script, avant de lancer les 20 sessions.
- **Alignement par session** : sans trigger, on cherche pour chaque session le décalage (−30 à
  +30 s) qui maximise la corrélation entre notre log-puissance et la DE fournie, pour les stimuli
  1 et 14. Une session est **signalée** si le meilleur décalage dépasse 2 s en valeur absolue.
- **Cohérence de la DE** : notre DE lissée (moyenne glissante de 20 s) est comparée à la DE fournie,
  clip par clip : corrélation temporelle par variable et corrélation spatiale par fenêtre.
  Résultats dans `results/j2_qc_de.csv`.
- **Nombre de fenêtres par clip** égal à la durée Excel.

## 10. Ce qui ne doit jamais fuiter

| Élément | Règle |
|---|---|
| Fenêtres d'un clip de test | Jamais dans l'apprentissage (découpage par clip, assertion). |
| Sujet de test (inter-sujets) | Aucune de ses sessions dans l'apprentissage (assertion). |
| `StandardScaler`, modèle | Ajustés sur l'apprentissage du pli seulement (`Pipeline`). |
| Hyperparamètres (C, k, γ), bande, lissage | Choisis par validation interne, jamais sur le test. |
| Lissage | Clip par clip, paramètres fixés à l'avance, rien d'appris. |
| Filtrage | Sans apprentissage ; il s'applique à l'enregistrement entier et peut étaler quelques échantillons de part et d'autre d'une frontière de clip. Négligeable : aucun label n'est utilisé. |

**Confusions connues que ce protocole ne peut pas éliminer** (à discuter dans les limites) :
ordre de présentation fixe, donc test toujours en fin de séance (confusion classe / temps), et mêmes
films pour tous les sujets (en inter-sujets, le modèle peut reconnaître le film).

## 11. Faiblesse testée (J4a) — prévue ici, détaillée dans `faiblesse.md`

1. **Réglage sur le test** : choisir (C, bande, lissage) en regardant le test (« oracle »), comparé
   au choix par validation interne. Les deux se calculent à partir des scores par valeur de C,
   sauvegardés pendant J3.
2. **Découpage par fenêtres** : séparation aléatoire stratifiée des fenêtres (même proportion
   apprentissage / test, graine 0), comparée au découpage par clips.

## 12. Résultats et reproductibilité

- Résultats bruts par session (ou pli), modèle, feature, bande, lissage et valeur d'hyperparamètre
  dans `results/*.csv`. Les tableaux et les figures sont régénérés depuis `results/`, sans
  réentraînement.
- Les temps de calcul sont notés dans `results/timings.csv`, et les versions dans `requirements.txt`.

## Journal des modifications

- **2026-12-07 (J2, après extraction, avant tout modèle)** : la règle d'alerte du §9 (décalage > 2 s) a signalé 8 sessions, surtout pour le stimulus 14, avec souvent des écarts de corrélation négligeables. Le test compare une log-puissance non lissée à une DE fournie lissée : son pic est très large, donc il résout mal le décalage. Nous avons ajouté un contrôle plus fin (`src/qc_alignment_perclip.py` : notre DE lissée sur 20 s contre la DE fournie, clip par clip) sur la session la plus signalée (2_1) et sur 1_1. Les décalages optimaux sont répartis autour de 0 (−4 à +4 s, une valeur isolée à −11 s), sans dérive avec le temps ; le stimulus 14 de 2_1 sort à 0 s (r = 0,62). **Décision : aucune exclusion, alignement Excel conservé pour toutes les sessions.** Résultat dans `results/j2_qc_alignment_perclip.txt`.
