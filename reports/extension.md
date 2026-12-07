# Extension (J4b) — L'avantage de DE sur ES vient-il seulement du logarithme ?

*Pré-enregistrement : cette section est commitée **avant tout calcul impliquant log(ES)**. Les résultats de J3
(par bande, par lissage, inter-sujets) étaient encore en cours de calcul et n'avaient pas été consultés. En
revanche, **l'échelle de baselines de J2 était connue** : elle donne déjà DE contre ES pour la configuration
principale ci-dessous (toutes bandes, LDS, SVM linéaire, accuracy équilibrée : DE 57,1 ± 11,5 % contre
ES 52,9 ± 11,3 %). Les résultats de l'extension sont ajoutés ensuite, dans la section « Résultats », sans
modifier ce qui précède.*

## 1. Hypothèse

Duan et al. écrivent que « pour une séquence EEG de longueur fixe, DE est équivalente au logarithme de ES dans
une bande donnée » (§III-B, réf. [7]). En effet, pour un signal gaussien filtré dans une bande, DE = ½ log(2πeσ²),
et σ² est proportionnelle à la puissance de la bande. DE n'est donc, à une constante près, qu'un **changement d'échelle
logarithmique** de ES.

**H_ext** : l'avantage de DE sur ES s'explique entièrement par la transformation logarithmique. Autrement dit :
1. log(ES) classe mieux que ES ;
2. log(ES) classe aussi bien que DE.

L'hypothèse est plausible : ES est une puissance positive à queue très lourde (asymétrie ≈ 169 pour γ sur FP1,
voir `notebooks/01_eda.ipynb`, §6). Après standardisation, quelques fenêtres extrêmes (artefacts) écrasent alors la
variance utile pour un classifieur linéaire, alors que le logarithme la rend presque symétrique.

## 2. Modification

Une seule modification : on remplace ES par **log(ES)** (logarithme népérien des mêmes valeurs ES, mêmes fenêtres,
mêmes bandes). Le lissage est appliqué **après** le logarithme, comme pour DE, qui est déjà dans le domaine
logarithmique. Tout le reste est identique : lissage clip par clip à paramètres fixés, `Pipeline`
(`StandardScaler` → `LinearSVC`), grille C ∈ {0,001 ; 0,01 ; 0,1 ; 1 ; 10}, validation interne à 4 plis groupés
par clip (un clip par classe), découpage 12/6 clips, graine 0.

DE (variance du signal filtré, Éq. 1) et log(ES) (TFCT de Hanning, 512 points) restent deux **estimateurs
différents**. S'ils ne diffèrent que par l'estimateur, H_ext prédit des performances proches.

## 3. Comparaison de référence

Les trois features **ES, log(ES) et DE**, évaluées sur **les mêmes plis, les mêmes fenêtres de test et le même
modèle**. Les trois sont recalculées dans le même script (`src/extension.py`) ; une assertion vérifie que les
fenêtres de test sont identiques.

- **Configuration principale (fixée)** : intra-séance, toutes bandes (310 variables), lissage **LDS** (cadre du
  Tableau II de l'article).
- **Configurations secondaires (exploratoires)** : intra-séance sans lissage, toutes bandes ; intra-séance LDS pour
  chaque bande isolée ; inter-sujets, toutes bandes, LDS (même protocole que J3 : `LeaveOneGroupOut`, une fenêtre
  sur 2 en apprentissage, C ∈ {0,001 ; 0,01 ; 0,1 ; 1}).

## 4. Métrique

Accuracy équilibrée sur les fenêtres de test, moyennée par sujet (session → sujet), n = 8 sujets. On rapporte aussi
l'accuracy.

Deux différences appariées par sujet, en points de pourcentage :
- **Δ_log = log(ES) − ES** (effet du logarithme) ;
- **Δ_reste = DE − log(ES)** (ce qui reste de l'avantage de DE une fois le logarithme pris en compte).

Pour chacune : moyenne, IC 95 % par bootstrap sur les sujets (10 000 tirages, graine 0), test de Wilcoxon exact
bilatéral, et nombre de sujets où la différence est positive.

## 5. Règle de conclusion (fixée à l'avance, configuration principale seulement)

| Verdict | Condition |
|---|---|
| **H_ext soutenue** | Δ_log > 0 avec p < 0,05 **et** \|moyenne de Δ_reste\| ≤ 2 points **et** IC 95 % de Δ_reste inclus dans [−5 ; +5] points |
| **H_ext réfutée** : DE apporte plus que le logarithme | Δ_reste > 2 points avec p < 0,05 |
| **H_ext réfutée** : le logarithme n'aide pas | Δ_log ≤ 0, ou Δ_log non significatif avec un IC 95 % qui contient 0 et une moyenne < 2 points |
| **Partiellement soutenue** | Δ_log > 0 avec p < 0,05, mais Δ_reste ne remplit ni la condition « soutenue » ni la condition « DE apporte plus » |
| **Non concluant** | tout autre cas |

Justification de la marge de ±2 points : c'est l'ordre de grandeur des écarts d'un réglage à l'autre attendus
avec 6 clips de test par session. Avec n = 8, une vraie équivalence ne peut pas être démontrée ; la règle est donc
descriptive, et ses limites seront discutées.

Si J3 ne montre **pas** d'avantage de DE sur ES (H1 non répliquée), l'extension reste interprétable : elle dit
alors si le logarithme change quelque chose à ES, et si DE et log(ES) sont interchangeables.

## 6. Ce qui ne changera pas après avoir vu les résultats
Configuration principale, métrique, grille, plis, marges et règle ci-dessus. Les analyses secondaires seront
présentées comme exploratoires.

---

## Résultats

*(ajoutés après les calculs)*
