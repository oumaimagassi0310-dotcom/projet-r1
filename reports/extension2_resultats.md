# Extension 2 (J5b) — Résultats

*Résultats du plan pré-enregistré dans `reports/extension2.md` (commit `49d1c9d`, poussé avant tout calcul). Ce
fichier-là n'a pas été modifié depuis. Les résultats sont rassemblés ici, à part, pour qu'il reste intact. Le
protocole a été suivi sans écart : mêmes 7 features, configuration toutes bandes + LDS, plis, grilles, statistiques
et règle de décision. Il n'y a donc pas de section « Écarts au pré-enregistrement ».*

Calcul : `src/extension2.py`. Résultats bruts : `results/extension2/intra.csv`, `inter.csv` et `preds_*.npz`.
Tableau : `results/extension2/tableau.md`. Figure : `figures/extension2.png`. Log : `results/extension2/run.log`.

## Contrôles

- **Cohérence avec l'extension 1** : ES, log(ES) et DE retrouvent exactement les scores de l'extension 1.
  - Intra-séance : 52,9 / 56,5 / 57,1 %. Sur la session de test 1_1, l'écart vaut 0,0 pour chaque valeur de C.
  - Inter-sujets : 35,2 / 41,2 / 41,0 %.
- **Anti-fuite** : les assertions sont passées dans les 20 sessions et les 56 plis. Train et test sont disjoints
  (clips en intra-séance, sujets en inter-sujets), les plis internes aussi, et les fenêtres de test sont les mêmes
  pour les 7 features.
- **Convergence** : tous les modèles ont convergé, sauf exp(z) en intra-séance. Là, 92 % des ajustements ont
  convergé, et un seul modèle retenu n'a pas convergé (session 1_2, C = 10). Les ajustements non convergés sont
  gardés tels quels et marqués `converged = False`.

## Tableau final

Accuracy équilibrée en %, moyenne ± écart-type sur 8 sujets (hasard 33,3 %). Δ = feature − ES, en points, avec IC
95 % bootstrap. « Sujets > ES » compte les sujets où la feature fait mieux que ES. p = Wilcoxon exact, corrigé par
Holm sur les 6 comparaisons, séparément pour chaque découpage.

| Feature | Intra : score | Δ vs ES | IC 95 % | Sujets > ES | p Holm | Inter : score | Δ vs ES | IC 95 % | Sujets > ES | p Holm |
|---|---|---|---|---|---|---|---|---|---|---|
| exp(z) | 47,9 ± 8,6 | −5,0 | [−7,9 ; −2,2] | 1/8 | 0,078 | 33,9 ± 1,1 | −1,3 | [−4,8 ; 1,4] | 2/8 | 0,94 |
| ES² | 46,0 ± 9,2 | **−7,0** | [−10,4 ; −3,9] | 0/8 | **0,047** | 33,6 ± 0,6 | −1,6 | [−5,0 ; 0,8] | 2/8 | 0,94 |
| ES | 52,9 ± 11,3 | réf. | | | | 35,2 ± 4,4 | réf. | | | |
| √ES | 54,9 ± 12,2 | +2,0 | [0,0 ; 4,2] | 5/8 | 0,59 | 44,1 ± 8,4 | **+8,9** | [4,9 ; 13,7] | 8/8 | **0,047** |
| rangs | 56,5 ± 10,9 | +3,6 | [−0,9 ; 7,7] | 5/8 | 0,59 | 42,8 ± 7,4 | **+7,7** | [3,6 ; 12,5] | 8/8 | **0,047** |
| log(ES) | 56,5 ± 13,3 | +3,5 | [−1,0 ; 7,7] | 7/8 | 0,44 | 41,2 ± 7,4 | **+6,0** | [2,5 ; 10,7] | 7/8 | **0,047** |
| DE | 57,1 ± 11,5 | +4,1 | [−1,2 ; 8,8] | 6/8 | 0,59 | 41,0 ± 5,3 | **+5,8** | [3,4 ; 8,1] | 8/8 | **0,047** |

p non corrigés en intra-séance : exp(z) 0,016 ; ES² 0,008 ; √ES 0,31 ; rangs 0,25 ; log(ES) 0,11 ; DE 0,20.
En inter-sujets : exp(z) 0,58 ; ES² 0,47 ; √ES, rangs et DE 0,008 ; log(ES) 0,016.

**Test de tendance** (ρ de Spearman par sujet entre le niveau de compression et le score, puis Wilcoxon contre 0) :
- intra-séance : ρ moyen = **+0,61**, ρ > 0 chez 6 sujets sur 8, **p = 0,031** ;
- inter-sujets : ρ moyen = **+0,76**, ρ > 0 chez 8 sujets sur 8, **p = 0,008**.

## Verdict (règle du §4, appliquée telle quelle)

**Intra-séance (règle formelle) : NON CONCLUANTE.**

| Condition | Résultat |
|---|---|
| (1) Tendance ρ > 0 avec p < 0,05 | **remplie** (+0,61 ; p = 0,031) |
| (2) Une feature compressive bat ES avec p_Holm < 0,05 | **non remplie** : le meilleur p_Holm vaut 0,44 (log(ES), 7 sujets sur 8) |
| (3) Aucun résultat significatif contraire | **remplie** : la seule comparaison significative, ES² < ES, va dans le sens de l'hypothèse |
| (4) log(ES), DE et rangs à ±2 points deux à deux | **remplie** : écarts de −0,6, −0,1 et +0,5 point |

Aucune condition de « contredite » n'est remplie. Mais la condition (2) manque pour « soutenue », donc le verdict est
« non concluante ».

**Inter-sujets (à titre indicatif) : H_comp SOUTENUE.** Les quatre conditions sont remplies :
- (1) ρ = +0,76, p = 0,008 ;
- (2) √ES, rangs, log(ES) et DE battent ES, chacun avec p_Holm = 0,047 ;
- (3) aucun résultat contraire ;
- (4) écarts de +0,3, −1,6 et −1,9 point entre log(ES), DE et rangs.

## Lecture (descriptive, au-delà de la règle)

- **Les données vont toutes dans le sens de l'hypothèse, sans la démontrer formellement en intra-séance.** La
  tendance est significative dans les deux découpages. Aucune comparaison ne va significativement dans le mauvais
  sens. Les trois compressions les plus fortes (log(ES), DE, rangs) donnent les mêmes résultats à moins de 2 points.
  Il ne manque qu'une victoire significative d'une feature compressive sur ES après Holm. Avec n = 8 et 6
  comparaisons, il faudrait pour cela que les 8 sujets aillent dans le même sens.
- **L'effet est plus net du côté dilatant.** Dilater les grandes valeurs fait nettement baisser le score en
  intra-séance :
  - ES² perd 7 points chez 8 sujets sur 8 ;
  - exp(z) perd 5 points chez 7 sujets sur 8.
  Les IC de ces deux pertes excluent 0. En inter-sujets, les deux features dilatantes tombent au hasard : le modèle
  prédit la même classe pour 98 à 99 % des fenêtres, contre 88 % pour ES.
- **Les rangs font aussi bien que le logarithme.** Ils ne gardent que l'ordre des valeurs, sans aucune échelle. Ils
  font autant que log(ES) en intra-séance (56,5 contre 56,5 %) et un peu mieux en inter-sujets (42,8 contre 41,2 %).
  Ce qui compte semble donc être de neutraliser la queue lourde. Ce n'est pas la forme logarithmique en elle-même,
  ni l'entropie.
- **L'ordre prédit n'est pas exact partout**, sur des écarts petits et non testés :
  - exp(z) fait un peu mieux que ES² (47,9 contre 46,0 % en intra-séance) ;
  - en inter-sujets, √ES (44,1 %) fait mieux que log(ES), DE et rangs.
  Une compression modérée semble donc déjà suffire en inter-sujets. Au-delà, comprimer davantage n'apporte plus
  rien.
- **Avec l'extension 1** : l'avantage de DE sur ES semble s'expliquer par la manière dont chaque feature traite
  les grandes valeurs de puissance. Les transformations monotones qui les compriment rapprochent ES de DE (√ES) ou
  l'amènent à son niveau (log, rangs). Celles qui les dilatent l'en éloignent. C'est une lecture descriptive : le
  verdict formel en intra-séance reste « non concluante ».

## Limites

- **n = 8 sujets.** Le plus petit p possible est 0,0078. Après Holm sur 6 comparaisons, il faut 8 sujets sur 8 pour
  conclure. La règle est donc exigeante. Elle a été fixée ainsi à l'avance, et le verdict n'est pas adapté aux
  résultats.
- **Place du lissage** : la fonction est appliquée avant le LDS pour √ES, ES² et log(ES), mais après le LDS pour exp
  et les rangs, qui sont appris sur le train. Cette asymétrie est imposée par la règle anti-fuite. Elle peut
  avantager ou désavantager exp et les rangs, d'une manière que nous n'avons pas mesurée.
- **Le niveau de compression est une échelle ordinale que nous avons choisie.** DE n'est pas une fonction de ES
  (c'est un autre estimateur), et log(ES), DE et rangs partagent le même niveau 5. La tendance mesure un ordre, pas
  une quantité de compression.
- **Une seule configuration** (toutes bandes, LDS, SVM linéaire). L'effet par bande et sans lissage n'a pas été
  testé.

## Durées mesurées (`results/extension2/timings.csv`, `run.log`)

| Étape | Durée |
|---|---|
| Test sur la session 1_1 | 2 min 19 s |
| Intra-séance, 20 sessions | ≈ 28 min (3,3 min avant l'arrêt demandé, puis 24,9 min après la relance) |
| Inter-sujets : exp(z) | 74,5 min |
| Inter-sujets : ES² | 4,4 min |
| Inter-sujets : ES | 18,0 min |
| Inter-sujets : √ES | 24,4 min |
| Inter-sujets : log(ES) | 11,2 min |
| Inter-sujets : DE | 13,0 min |
| Inter-sujets : rangs | 12,4 min |
| **Total des calculs** | **≈ 3 h 10** (dont 2 h 39 pour l'inter-sujets) |

L'estimation de départ, faite d'après l'extension 1, était de 1 h 45 à 2 h. Elle était trop basse, surtout à
cause de exp(z) en inter-sujets (74,5 min). Aucun pli n'a dépassé 2 heures.
