# Faiblesse testée (J4a) — combien gagne-t-on en trichant sans le vouloir ?

Plan fixé à l'avance dans `protocole.md` §11. Données : SEED-GER, intra-séance, SVM linéaire, accuracy équilibrée,
moyenne ± écart-type sur 8 sujets (session → sujet). Gains appariés par sujet : IC 95 % par bootstrap (10 000 tirages,
graine 0) et test de Wilcoxon exact bilatéral (avec n = 8, le plus petit p possible est 0,0078).

Scripts : `src/experiments.py windowsplit` (calcul), `src/faiblesse.py` (tableaux), `src/figures.py leakage` (figure).
Résultats bruts : `results/j3_intra.csv` (scores de test enregistrés pour **chaque** valeur de C, utilisés ici
seulement), `results/j4a_windowsplit.csv`. Tableaux : `results/tables/j4a_tuning.md`, `j4a_windowsplit.md`,
`j4a_per_subject.csv`. Figure : `figures/leakage.png`.

## Pourquoi ces deux faiblesses

L'article ne dit pas comment C a été choisi (§III-D). Il rapporte la meilleure bande, le meilleur lissage et la
meilleure feature sur le même ensemble de test, sans validation séparée. Il donne aussi peu de détails sur la façon
dont les fenêtres sont réparties. Ces deux pratiques sont courantes dans la littérature EEG-émotion, et elles
peuvent gonfler les scores. Nous mesurons ce gain artificiel sur nos données.

## 1. Réglage sur le test

Pour chaque session, on compare deux façons de choisir :
- **correcte** : le choix est fait par validation interne à 4 plis groupés par clip, sur l'apprentissage seul ;
- **sur le test (« oracle »)** : on prend la configuration qui donne le meilleur score de test.

| Feature | Ce qui est choisi | Correct | Sur le test | Gain (points) | IC 95 % | Sujets avec gain |
|---|---|---|---|---|---|---|
| DE | C seul (toutes bandes, LDS) | 57,1 ± 11,5 | 59,0 ± 11,8 | **+1,9** | [1,0 ; 2,9] | 8/8 (p = 0,008) |
| DE | C + bande + lissage (90 combinaisons) | 51,1 ± 9,5 | 65,4 ± 10,1 | **+14,3** | [11,4 ; 17,2] | 8/8 (p = 0,008) |
| ES | C seul (toutes bandes, LDS) | 52,9 ± 11,3 | 55,4 ± 11,9 | **+2,4** | [1,4 ; 3,6] | 8/8 (p = 0,008) |
| ES | C + bande + lissage (90 combinaisons) | 50,4 ± 11,4 | 62,9 ± 9,1 | **+12,5** | [8,6 ; 16,6] | 8/8 (p = 0,008) |

Lecture :
- Régler **C seul** sur le test ajoute environ 2 points. C'est petit, mais le gain est systématique : 8 sujets sur 8.
- Choisir **ensemble** C, la bande et le lissage sur le test ajoute 12 à 14 points. Avec seulement 6 clips de test,
  le score de test est très bruité. Prendre le maximum parmi 90 combinaisons (6 bandes × 3 lissages × 5 valeurs de C) revient surtout à choisir le bruit
  le plus favorable.
- Faire ce même choix **honnêtement**, par validation interne, donne 51,1 % pour DE. C'est **moins** que la
  configuration fixée à l'avance (toutes bandes, LDS : 57,1 %). Avec 12 clips d'apprentissage, la validation interne
  est elle aussi trop bruitée pour choisir parmi 90 combinaisons. Fixer la configuration principale à l'avance,
  comme le fait notre protocole, est donc à la fois plus honnête et plus efficace.
- Comparé au protocole fixé, choisir tout sur le test fait gagner +8,3 points pour DE et +10,0 pour ES
  (`figures/leakage.png`).

**Effet sur la conclusion DE contre ES.** Avec un choix sur le test, l'écart DE − ES passe de +4,1 à +2,5 points
(p = 0,20 dans les deux cas). Le réglage sur le test gonfle les deux features à peu près autant. Il ne crée pas
l'avantage de DE, mais il gonfle les niveaux absolus.

## 2. Découpage par fenêtres au lieu de clips

- **Découpage par fenêtres** : 31 % des fenêtres sont tirées au hasard pour le test, de façon stratifiée par classe
  (graine 0). C'est la même proportion que les 6 clips sur 18. La validation interne se fait aussi par fenêtres.
- **Découpage par clips** : notre protocole (12 clips en apprentissage, 6 en test, validation interne groupée par
  clip).

| Feature | Lissage | Par clips | Par fenêtres | Gain (points) | IC 95 % | Sujets avec gain |
|---|---|---|---|---|---|---|
| DE | aucun | 50,0 ± 9,3 | 76,4 ± 4,5 | **+26,4** | [21,9 ; 30,4] | 8/8 (p = 0,008) |
| DE | LDS | 57,1 ± 11,5 | **100,0 ± 0,0** | **+42,9** | [35,0 ; 49,7] | 8/8 (p = 0,008) |
| ES | aucun | 46,3 ± 7,9 | 64,0 ± 7,9 | **+17,7** | [14,6 ; 21,3] | 8/8 (p = 0,008) |
| ES | LDS | 52,9 ± 11,3 | 97,0 ± 6,5 | **+44,1** | [37,6 ; 51,4] | 8/8 (p = 0,008) |

**Mécanisme.** Avec le découpage par fenêtres, les 18 clips de chaque session sont présents **à la fois** en
apprentissage et en test (vérifié : 18 clips partagés sur 18, dans chaque session). Or les fenêtres voisines d'un même
clip se ressemblent beaucoup : l'autocorrélation d'une fenêtre à la suivante vaut 0,25 sans lissage et 0,99 avec le
LDS (`notebooks/01_eda.ipynb`). Le modèle n'a donc pas besoin de reconnaître l'émotion : il lui suffit de
reconnaître **le clip** (et son moment dans la séance), puis d'en recopier le label. Le lissage rend toutes les
fenêtres d'un clip presque identiques, ce qui explique les 100 %. Ce n'est pas une fuite du lissage à travers la
frontière apprentissage/test : le lissage reste dans chaque clip, et c'est le découpage qui place le même clip des
deux côtés.

**Effet sur la conclusion DE contre ES.** Sans lissage, le découpage par fenêtres **fait apparaître un avantage de DE
très net et « significatif »** : +12,4 points, IC [8,9 ; 16,2], 8 sujets sur 8, p = 0,008. Avec le bon découpage, il
n'est que de +3,7 points (p = 0,20). Un protocole qui fuit peut donc non seulement gonfler les scores, mais aussi
**amplifier une différence entre features**. Avec le LDS, les deux features saturent près de 100 % : l'écart n'a plus
de sens (+3,0 points, IC [0,0 ; 7,6], p = 0,50).

## 3. Ce que cela dit de l'article

- L'article teste sur les 4 derniers clips (§III-D), donc **par clips** : la faiblesse 2 ne s'applique pas à son
  protocole intra-séance. Notre mesure sert d'avertissement pour les reproductions et pour les travaux qui
  mélangent les fenêtres.
- En revanche, l'article ne dit pas comment C a été réglé. Il compare aussi 5 bandes, 3 lissages et 4 features sur
  le même ensemble de test. La faiblesse 1 peut donc s'appliquer. Sur nos données, ce choix vaut de 2 points (C seul)
  à 14 points (C, bande et lissage ensemble).
- Ni l'une ni l'autre faiblesse ne suffit à expliquer l'écart de 25 à 30 points entre nos scores et ceux de
  l'article. La tâche à 3 classes, la sélection des fenêtres par le capteur de pression et le nettoyage manuel des
  artefacts restent les écarts principaux (`reports/ecarts.md`).

## 4. Limites

- Le choix « sur le test » est un plafond : un auteur n'essaie pas forcément les 90 combinaisons. Le vrai gain se
  situe probablement entre la ligne « C seul » et la ligne « C + bande + lissage ».
- Le découpage par fenêtres n'a été évalué qu'en intra-séance, toutes bandes, avec et sans LDS (4 configurations).
- n = 8 sujets : les p-values ne peuvent pas descendre sous 0,0078. Les intervalles de confiance sont donnés pour
  la taille des effets.
