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

*Ajoutés le 2026-12-08 après les calculs. Les sections 1 à 6 ci-dessus n'ont pas été modifiées.*

Calcul : `src/extension.py` (intra-séance : 56 min, 20 sessions × 21 configurations ; inter-sujets : 34 min).
Résultats bruts : `results/j4b_extension.csv` et `preds_j4b_extension_*.npz`. Tableau : `results/tables/j4b_extension.md`.
Figure : `figures/extension.png`. Contrôles :
- l'assertion « mêmes fenêtres de test pour ES, log(ES), DE » est passée dans les 20 sessions ;
- les scores ES et DE recalculés sont **identiques** à ceux de J3 (même calcul déterministe).

### Analyse principale (intra-séance, toutes bandes, LDS, accuracy équilibrée, n = 8)

| ES | log(ES) | DE |
|---|---|---|
| 52,9 ± 11,3 | 56,5 ± 13,3 | 57,1 ± 11,5 |

| Différence | Moyenne (points) | IC 95 % | Sujets > 0 | p (Wilcoxon) |
|---|---|---|---|---|
| Δ_log = log(ES) − ES | **+3,5** | [−1,0 ; 7,7] | 7/8 | 0,11 |
| Δ_reste = DE − log(ES) | **+0,6** | [−2,1 ; 3,3] | 4/8 | 0,74 |

**Verdict selon la règle pré-enregistrée : NON CONCLUANT.**
- La condition « soutenue » exige Δ_log > 0 avec p < 0,05. Ici p = 0,11 ; la condition n'est donc pas remplie.
- « Réfutée, le logarithme n'aide pas » exige une moyenne de Δ_log inférieure à 2 points. Elle est de 3,5 ; ce
  verdict ne s'applique donc pas non plus.
- « Réfutée, DE apporte plus que le logarithme » exige Δ_reste > 2 points. Il est de 0,6 ; ce verdict ne s'applique
  pas.

### Lecture (descriptive, au-delà de la règle)
- **Une moitié de l'hypothèse tient : DE ≈ log(ES).** Δ_reste vaut +0,6 point, avec un IC étroit [−2,1 ; 3,3],
  entièrement dans la marge pré-enregistrée de ±5 points, et sa moyenne est sous le seuil de 2 points. Avec ce
  modèle et ces données, DE (variance du signal filtré) et log(ES) (TFCT) classent pareil, alors qu'ils sont calculés
  par deux estimateurs différents. C'est cohérent avec l'affirmation de l'article : « DE est équivalente au logarithme
  de ES dans une bande donnée ».
- **L'autre moitié n'est pas démontrée : le logarithme améliore ES** de 3,5 points en moyenne, chez 7 sujets sur 8,
  mais sans signification avec n = 8. C'est le même ordre de grandeur, avec la même incertitude, que l'écart DE − ES
  de J3 (+4,1 points, p = 0,20). Autrement dit, **tout l'avantage de DE sur ES se retrouve entre ES et log(ES)**,
  mais cet avantage n'est lui-même pas significatif en intra-séance.

### Analyses secondaires (exploratoires, la règle n'y est appliquée qu'à titre indicatif)

| Configuration | ES | log(ES) | DE | Δ_log | Δ_reste | Verdict indicatif |
|---|---|---|---|---|---|---|
| Intra, toutes bandes, sans lissage | 46,3 | 49,2 | 50,0 | +2,9 (p = 0,20) | +0,8 [0,0 ; 1,5] | non concluant |
| Intra, δ, LDS | 38,7 | 41,7 | 41,8 | +3,0 (p = 0,016) | 0,0 | soutenue |
| Intra, θ, LDS | 40,7 | 42,0 | 43,0 | +1,4 | +1,0 | le log n'aide pas |
| Intra, α, LDS | 45,8 | 46,8 | 48,8 | +1,1 | +2,0 | le log n'aide pas |
| Intra, β, LDS | 49,4 | 53,3 | 51,0 | +3,9 | −2,3 | non concluant |
| Intra, γ, LDS | 48,7 | 54,8 | 53,1 | +6,1 (p = 0,11) | −1,6 | non concluant |
| **Inter-sujets, toutes bandes, LDS** | **35,2** | **41,2** | **41,0** | **+6,0 [2,5 ; 10,7], p = 0,016, 7/8** | **−0,3 [−4,1 ; 2,8]** | **soutenue** |

- **Inter-sujets** : c'est là que le logarithme compte le plus. ES seule s'effondre au niveau du hasard (un
  classifieur presque constant, voir `ecarts.md` §5). log(ES) remonte exactement au niveau de DE (41,2 contre
  41,0 %). Le mécanisme proposé au §1 (queue lourde et différences d'échelle qu'un `StandardScaler` ne corrige pas)
  explique bien ce cas.
- **Par bande**, Δ_reste reste entre −2,3 et +2,0 points. Dans β et γ, log(ES) fait même un peu mieux que DE.
  Aucune bande ne montre un avantage propre à DE.
- Ces analyses étant exploratoires et non corrigées pour les comparaisons multiples, elles ne changent pas le
  verdict principal.

### Conclusion de l'extension
Le verdict pré-enregistré est **non concluant**. Mais les données ne contredisent aucune des deux moitiés de
l'hypothèse :
- **DE et log(ES) sont interchangeables** dans toutes les configurations testées (Δ_reste entre −2,3 et +2,0
  points) ;
- **le gain de DE sur ES passe en entier par le logarithme**. Ce gain n'est significatif qu'en inter-sujets (où ES
  brute échoue), pas en intra-séance avec 8 sujets.

En pratique, la « supériorité de DE » rapportée par l'article s'explique au moins en partie par une transformation
logarithmique qu'on peut appliquer à ES. Ce n'est probablement pas une propriété de l'entropie elle-même.

**Incident** : une première version de `figures/extension.png` mélangeait les plis inter-sujets avec les sessions
intra-séance dans la moyenne par sujet. Les barres LDS étaient donc trop basses d'environ 5 points. Le tableau et le
verdict n'étaient pas touchés, car ils séparent les découpages. La figure est corrigée : elle filtre `split ==
"intra"` (`reports/journal.md`).
