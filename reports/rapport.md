# L'entropie différentielle classe-t-elle mieux l'émotion que l'énergie spectrale ? Réplication conceptuelle de Duan et al. (2013) sur SEED-GER

ECUE DMI-BCI, EPISEN — Projet R1. HAMDI Hajer, GASSI Oumaima, AKDEN Eda.
Dépôt : ce dossier Git (commits J1 à J5). Tous les chiffres viennent de `results/` et se régénèrent avec les commandes
de l'annexe, sans réentraînement.

---

## 1. Problème

Pour reconnaître une émotion à partir de l'EEG, on résume chaque fenêtre de signal par des variables
fréquentielles, puis on apprend un classifieur. Duan, Zhu et Lu (2013) proposent l'**entropie différentielle (DE)**,
définie pour un signal gaussien filtré dans une bande par DE = ½ log(2πeσ²). Ils la comparent à l'**énergie
spectrale (ES)**, la puissance moyenne de la bande. Selon eux, la DE donne de meilleurs résultats : 84,22 % contre
76,56 % d'accuracy moyenne (Tableau II, ligne *Ave.*, colonne *Total*). La bande γ y est aussi la meilleure bande
isolée.

Nous posons la même question sur un autre jeu de données, SEED-GER. **Sur SEED-GER, avec un protocole sans fuite,
la DE classe-t-elle mieux l'émotion que l'ES, et la bande γ est-elle la meilleure ?** C'est une **réplication
conceptuelle** : la population, les films, le matériel et le nombre de classes changent. On compare donc le
**sens de l'effet**, pas la valeur.

Deux hypothèses ont été fixées dans `reports/protocole.md` avant le code :
- **H1** (principale) : en intra-séance, toutes bandes, lissage LDS, l'accuracy équilibrée moyenne par sujet est plus
  élevée avec DE qu'avec ES ;
- **H2** (secondaire) : pour DE avec LDS, γ est la meilleure des 5 bandes isolées.

## 2. Article et données

### 2.1 L'article
Duan et al. enregistrent 6 volontaires, 2 séances chacun, soit 12 expériences (§II-B), avec 62 voies. Ils
sous-échantillonnent à 200 Hz et retirent les artefacts « manuellement » (§III-A). Les variables sont DE et ES sur
5 bandes (δ 1–3, θ 4–7, α 8–13, β 14–30, γ 31–50 Hz) et 62 voies, soit 310 variables, plus des asymétries entre
hémisphères (DASM, RASM). Elles sont calculées sur des fenêtres de 1 s, puis lissées par un système dynamique
linéaire (LDS). La tâche est binaire (positif contre négatif). Seuls les passages où le sujet a signalé une émotion
avec un capteur de pression sont gardés. Le classifieur est un SVM linéaire, appris sur les 8 premiers clips de
l'expérience et testé sur les 4 derniers (§III-D). Plusieurs points manquent : la valeur de C et la façon de la
choisir, la normalisation, les paramètres du LDS, et toute mesure de dispersion (`reports/carte.md` §3).

### 2.2 SEED-GER
SEED-GER est le volet allemand de SEED (BCMI, SJTU), et son accès est réservé au cours. Il comprend 8 sujets : les
sujets 1 à 4 ont 3 sessions, les sujets 5 à 8 en ont 2, soit 20 sessions. On utilise 18 clips par session (les
stimuli 2 et 19 sont exclus par les auteurs du jeu), 6 par classe (négatif, neutre, positif), de 97 à 420 s chacun.
L'EEG brut est fourni en `.cnt` (Neuroscan, 66 voies, 1000 Hz), ainsi qu'une DE précalculée.

L'exploration (`notebooks/01_eda.ipynb`, `reports/carte.md`) a établi six faits qui orientent tout le protocole :
1. **La DE fournie est déjà lissée**, clip par clip (autocorrélation d'une fenêtre à la suivante de 0,998). Elle ne
   peut donc pas servir à comparer « sans lissage » et « avec lissage », et ES n'est pas fourni. Nous recalculons
   **DE et ES depuis les `.cnt`**, avec le même traitement. La DE fournie ne sert qu'au contrôle de cohérence.
2. **Pas de triggers** : la table d'événements des `.cnt` est vide. Les clips sont découpés selon les horaires de
   l'Excel, mesurés depuis le début de l'enregistrement. L'alignement a été vérifié pour chaque session, clip par
   clip, par corrélation avec la DE fournie.
3. **L'ordre des clips est le même** dans les 20 sessions. Les 6 clips de test sont donc toujours les mêmes films,
   en fin de séance.
4. **Les labels** sont un label par clip, recopié sur toutes ses fenêtres. Les colonnes d'auto-évaluation (éveil,
   PANAS) de l'Excel sont vides. On ne peut donc ni vérifier que chaque sujet a ressenti l'émotion visée, ni
   sélectionner les passages comme le fait l'article.
5. **Les classes sont déséquilibrées en nombre de fenêtres**, car la durée des clips varie. Sur 1_1, le classifieur
   majoritaire obtient 42,9 % d'accuracy, mais 33,3 % d'accuracy équilibrée.
6. **ES a une distribution à queue très lourde** (asymétrie ≈ 169 pour γ sur FP1), contrairement à DE (≈ 1,0),
   déjà logarithmique.

**Individu statistique.** L'observation est une fenêtre de 1 s, mais les fenêtres d'un même clip ne sont pas
indépendantes (autocorrélation de 0,25 sans lissage, 0,99 avec le LDS). L'unité d'indépendance est le **clip** pour
le découpage intra-séance et le **sujet** pour le découpage inter-sujets. L'incertitude est calculée **sur les
sujets** (n = 8).

## 3. Protocole de reproduction

Le protocole complet est dans `reports/protocole.md`, commité avant le code. Tous les paramètres sont dans
`configs/r1.yaml`.

**Features** (`src/features.py`, sans apprentissage) :
- lecture MNE, 62 voies, µV ; sous-échantillonnage à 200 Hz ; passe-bande 1–50 Hz ; fenêtres de 1 s alignées sur
  l'Excel ;
- **ES** : TFCT à 512 points, fenêtre de Hanning de 1 s, puis moyenne de |X(f)|² dans chaque bande ;
- **DE** : Éq. 1 appliquée à la variance du signal filtré dans chaque bande (Butterworth d'ordre 4, phase nulle) ;
- **DASM, RASM** : différence et ratio de DE sur 26 paires de voies (le Tableau I en liste 27, mais F7–F8 y figure
  deux fois).

**Lissage** : clip par clip, **avant** le `Pipeline`, avec des paramètres fixés à l'avance :
- aucun ;
- moyenne glissante de 20 s ;
- LDS : marche aléatoire lissée par Kalman puis RTS, avec Q/R = 0,01, soit un gain stationnaire ≈ 2/21, l'équivalent
  de 20 s.

Rien n'est appris sur les données et le lissage ne traverse aucune frontière de clip. Dans un clip de test, il
utilise cependant les fenêtres futures du même clip : c'est un traitement hors ligne, comme dans l'article.

**Découpages** :
- **Intra-séance** (principal) : clips 1–12 en apprentissage (4 par classe), clips 13–18 en test (2 par classe),
  comme le découpage fourni avec SEED-GER. La validation interne a 4 plis groupés par clip ; chaque pli contient un
  clip par classe.
- **Inter-sujets** (exploratoire) : `LeaveOneGroupOut` sur les 8 sujets, validation interne `GroupKFold` à 3 plis
  groupés par sujet. Pour une question de temps de calcul, l'apprentissage n'utilise qu'une fenêtre sur 2 ; le test
  les utilise toutes.

**Modèles** : un `Pipeline` `StandardScaler` → modèle, ajusté sur l'apprentissage du pli seulement. Les
hyperparamètres maximisent l'accuracy équilibrée en validation interne ; le modèle est ensuite réappris sur tout
l'apprentissage et testé une fois. Échelle de baselines : classe majoritaire, régression logistique, kNN, SVM RBF,
puis SVM linéaire, le modèle de l'article.

**Métriques et statistiques** :
- l'accuracy équilibrée est la métrique principale ; l'accuracy est rapportée pour comparer à l'article ;
- agrégation : session → sujet → moyenne ± écart-type sur 8 sujets ;
- **mêmes fenêtres de test** pour tous les modèles et toutes les features, vérifié par une assertion sur
  l'empreinte des identifiants de test ;
- test **apparié** de Wilcoxon exact sur les 8 différences par sujet, avec un IC 95 % par bootstrap sur les sujets ;
  un seul test principal (H1) ; correction de Holm dans chaque famille exploratoire.

**Ce qui ne doit jamais fuiter** (`protocole.md` §10) : aucune fenêtre d'un clip de test ni aucune session d'un
sujet de test en apprentissage, ce que vérifient des assertions. Le scaler, le modèle et les hyperparamètres ne
voient que l'apprentissage. Le test n'est jamais utilisé pour choisir C, la bande ou le lissage : la configuration
principale est fixée à l'avance.

## 4. Résultats et écarts

### 4.1 Échelle de baselines
Intra-séance, toutes bandes, accuracy équilibrée (`results/tables/table_ladder.md`, `figures/ladder.png`) :

| Modèle | DE, LDS | ES, LDS | DE, sans lissage | ES, sans lissage |
|---|---|---|---|---|
| Classe majoritaire | 33,3 | 33,3 | 33,3 | 33,3 |
| Régression logistique | 55,5 ± 11,9 | 50,0 ± 13,7 | 50,7 ± 8,3 | 46,2 ± 7,6 |
| kNN | 49,2 ± 9,0 | 49,3 ± 9,8 | 45,0 ± 8,4 | 39,5 ± 7,3 |
| SVM RBF | 55,3 ± 11,8 | 48,2 ± 12,8 | 48,7 ± 9,4 | 45,3 ± 9,0 |
| **SVM linéaire** | **57,1 ± 11,5** | **52,9 ± 11,3** | 50,0 ± 9,3 | 46,3 ± 7,9 |

Tous les modèles appris dépassent nettement le hasard. Le SVM linéaire de l'article est le meilleur, et un modèle
non linéaire n'apporte rien. DE est devant ES pour presque tous les modèles ; la seule exception est le kNN avec
LDS, où les deux sont à égalité.

### 4.2 Tableau principal : article contre reproduction
SVM linéaire, intra-séance, LDS (`results/tables/table_main.md`, `figures/bands.png`) :

| Feature | Source | δ | θ | α | β | γ | **Total** |
|---|---|---|---|---|---|---|---|
| ES | Article (acc., 2 classes) | 60,31 | 62,13 | 67,77 | 76,16 | 77,02 | **76,56** |
| ES | Reproduction (acc. équilibrée, 3 classes) | 38,7 ± 7,9 | 40,7 ± 7,6 | 45,8 ± 6,4 | 49,4 ± 14,0 | 48,7 ± 12,2 | **52,9 ± 11,3** |
| DE | Article (acc., 2 classes) | 54,64 | 59,83 | 67,29 | 81,49 | 84,25 | **84,22** |
| DE | Reproduction (acc. équilibrée, 3 classes) | 41,8 ± 5,8 | 43,0 ± 6,0 | 48,8 ± 8,9 | 51,0 ± 13,0 | 53,1 ± 12,4 | **57,1 ± 11,5** |
| DASM | Article | 53,62 | 56,82 | 62,43 | 79,11 | 80,99 | 80,96 |
| DASM | Reproduction | — | — | — | — | 50,9 ± 16,4 | 53,0 ± 11,1 |
| RASM | Article | 55,32 | 57,80 | 60,31 | 76,99 | 81,87 | 83,28 |
| RASM | Reproduction | — | — | — | — | 47,4 ± 16,5 | 53,0 ± 9,0 |

Hasard : 50 % dans l'article, 33,3 % ici.

**H1 : même sens, non significatif.** Sur 8 sujets, DE − ES = **+4,1 points**, IC 95 % [−1,2 ; 8,8]. DE est devant
pour 6 sujets sur 8, avec p = 0,20 (Wilcoxon exact). L'article rapporte +7,7 points sur 2 classes, sans mesure
d'incertitude. Dans les 18 configurations (6 configurations de bande × 3 lissages), DE est au moins égale à ES en
accuracy équilibrée, avec un écart de +0,4 à +6,0 points. Après correction de Holm, une seule comparaison reste
significative : la bande δ avec moyenne glissante, et elle n'était pas une hypothèse
(`results/tables/table_de_vs_es.md`, `figures/paired.png`).

**H2 : même classement, non significatif.** γ est la meilleure bande isolée pour DE (53,1 %), devant β (51,0 %) et
α (48,8 %). Mais l'écart γ − β (+2,2 points, p_Holm = 0,92) et l'écart γ − α ne sont pas significatifs, et les
5 bandes ensemble font mieux (57,1 %). Comme dans l'article, les basses fréquences (δ, θ) sont les moins bonnes.

**Lissage.** Pour DE, l'ordre est le même que dans le Tableau IV de l'article : sans lissage 50,0, moyenne glissante
56,8, LDS 57,1 (article : 79,78 < 83,46 < 84,22). Le lissage apporte autant que le choix de la feature
(`figures/smoothing.png`).

### 4.3 Inter-sujets (exploratoire)
`LeaveOneGroupOut` sur les 8 sujets, toutes bandes, accuracy équilibrée (`reports/ecarts.md` §5,
`figures/paired.png`, à droite) :

| Lissage | DE | ES | DE − ES | IC 95 % | Sujets DE > ES | p (Holm) |
|---|---|---|---|---|---|---|
| Sans lissage | 41,8 ± 6,1 | 33,4 ± 0,1 | +8,4 | [4,7 ; 12,6] | 7/8 | 0,047 |
| Moyenne glissante | 42,0 ± 6,6 | 34,7 ± 2,8 | +7,3 | [3,6 ; 10,8] | 7/8 | 0,094 |
| LDS | 41,0 ± 5,3 | 35,2 ± 4,4 | +5,8 | [3,4 ; 8,1] | 8/8 | 0,047 |

D'un sujet à l'autre, **aucune feature ne se généralise bien**. DE ne dépasse le hasard que de 8 points, et **ES est
au niveau du hasard** dans toutes les configurations. Les prédictions sauvegardées montrent que, sans lissage, le
modèle ES prédit presque toujours une seule classe (90 à 100 % des fenêtres selon le sujet). L'écart DE − ES est
donc positif et souvent significatif, mais il vient de l'effondrement d'ES, pas d'une bonne performance de DE.
Explication probable : l'échelle d'ES varie beaucoup d'un sujet à l'autre et sa queue est lourde, ce qu'une
standardisation apprise sur les autres sujets ne corrige pas. En accuracy simple, l'écart disparaît, car un
classifieur constant obtient déjà 40,6 %.

### 4.4 Pourquoi nos scores sont plus bas
La liste complète est dans `reports/ecarts.md`. Par ordre d'importance probable :
1. **Trois classes au lieu de deux** : le hasard passe de 50 à 33 %, et la classe neutre s'ajoute aux deux classes de l'article.
2. **Pas de sélection des passages émotionnels.** L'article ne garde que les instants signalés par le capteur de
   pression ; nous gardons tout le clip, donc beaucoup de fenêtres sans émotion marquée.
3. **Pas de nettoyage manuel des artefacts**, ce qui pénalise surtout ES (valeurs extrêmes).
4. **Population, films et matériel différents.**
5. **Réglages inconnus de l'article** (C, LDS, normalisation) : si C ou la bande ont été choisis sur le test, les
   scores publiés sont optimistes (section 5).
6. **Confusion classe/temps** propre à SEED-GER : l'ordre des clips est fixe et le test est toujours en fin de séance.

Contrôle de cohérence : notre DE lissée et la DE fournie ont une corrélation spatiale médiane de 0,57 à 0,85 selon
la session, et une corrélation temporelle médiane de 0,46 à 0,61. Elles sont cohérentes sans être identiques, car
l'estimateur et le lissage des auteurs ne sont pas connus.

## 5. Faiblesse testée

Le détail est dans `reports/faiblesse.md` et `figures/leakage.png`. Nous avons testé deux pratiques qui peuvent
gonfler les scores, sans les corriger après coup, puisque notre protocole les évite dès le départ.

**Réglage sur le test.** Les scores de test de J3 sont enregistrés pour chaque valeur de C, ce qui permet de rejouer
le choix « sur le test » sans nouveau calcul :
- choisir **C seul** sur le test fait gagner +1,9 point pour DE et +2,4 pour ES, chez les 8 sujets sur 8 ;
- choisir **C, la bande et le lissage ensemble** (90 combinaisons) fait gagner +14,3 et +12,5 points, avec
  IC [11,4 ; 17,2] pour DE.

Avec 6 clips de test, le score de test est très bruité, et en prendre le maximum revient surtout à choisir le bruit
le plus favorable. Le même choix fait **honnêtement**, par validation interne, donne 51,1 % pour DE, **moins** que
la configuration fixée à l'avance (57,1 %) : avec si peu de clips, choisir parmi 90 combinaisons sur-ajuste même la
validation interne.

**Découpage par fenêtres.** On tire 31 % des fenêtres au hasard pour le test, au lieu de tester des clips entiers :
- les scores gagnent de +18 à +44 points ; **DE avec LDS atteint 100 %** pour les 8 sujets ;
- les 18 clips se retrouvent des deux côtés, et le modèle n'a qu'à reconnaître le clip ;
- surtout, **sans lissage, la fuite amplifie l'écart DE − ES**, de +3,7 points (p = 0,20) à +12,4 points
  (IC [8,9 ; 16,2], 8/8, p = 0,008). Un protocole qui fuit peut donc faire paraître solide une différence fragile.

**Ce que cela dit de l'article.** Il teste par clips (les 4 derniers), donc la seconde faiblesse ne le concerne pas
directement. La première peut le concerner, puisque C n'est pas documenté et que bandes, lissages et features sont
comparés sur le même test. Sur nos données, l'effet va de 2 à 14 points. Aucune des deux faiblesses n'explique
seule l'écart de 25 à 30 points entre nos scores et les siens.

**Relecture croisée.** La grille `reports/relecture.md` (sections A à E : données, découpage et fuites, statistiques,
extension, reproductibilité) est prête pour le groupe relecteur. *Le retour de relecture n'avait pas encore été reçu au gel du dépôt : il sera ajouté dans `reports/relecture.md`, avec le commit relu.*

## 6. Extension : l'avantage de DE vient-il seulement du logarithme ?

**Hypothèse** (`reports/extension.md`, commité avant tout calcul impliquant log(ES)) : pour un signal gaussien,
DE = ½ log(2πeσ²), donc à une constante près le logarithme d'une puissance de bande. L'avantage de DE pourrait
venir **uniquement du logarithme**, qui rend symétrique une ES à queue très lourde. **Modification** : une seule, on
remplace ES par log(ES), avec les mêmes fenêtres, le même lissage, le même `Pipeline`, les mêmes plis et la même
grille. **Métrique** : accuracy équilibrée par sujet ; Δ_log = log(ES) − ES et Δ_reste = DE − log(ES). **Règle de
conclusion fixée à l'avance** : « soutenue » si Δ_log > 0 avec p < 0,05 **et** |Δ_reste| ≤ 2 points avec un IC dans
[−5 ; +5].

**Résultat principal** (intra-séance, toutes bandes, LDS) : ES 52,9 ± 11,3 ; log(ES) 56,5 ± 13,3 ; DE 57,1 ± 11,5.
- Δ_log = +3,5 points, IC [−1,0 ; 7,7], 7 sujets sur 8, p = 0,11 ;
- Δ_reste = +0,6 point, IC [−2,1 ; 3,3], p = 0,74.

**Verdict pré-enregistré : non concluant.** Le logarithme n'améliore pas ES de façon significative avec 8 sujets.

**Lecture** (`figures/extension.png`) :
- **DE et log(ES) sont interchangeables.** Δ_reste reste entre −2,3 et +2,0 points dans les 8 configurations testées,
  alors que les deux sont calculés par des estimateurs différents.
- **Tout l'écart DE − ES de J3 se retrouve entre ES et log(ES).**
- **En inter-sujets** (exploratoire), ES brute s'effondre au hasard (35,2 %), et log(ES) remonte exactement au
  niveau de DE (41,2 contre 41,0 %) : Δ_log = +6,0 points, p = 0,016. Le verdict indicatif y est « soutenue ».

**Conclusion** : la « supériorité de DE » tient au moins en partie à une transformation logarithmique, que l'on peut
appliquer à ES. Ce n'est probablement pas une propriété de l'entropie. Ce résultat est prudent : n = 8, et le verdict
principal est non concluant.

## 6 bis. Extension 2 : le gain de DE vient-il de la compression des grandes valeurs ?

**Hypothèse** (`reports/extension2.md`, commité et poussé avant tout calcul) : si le logarithme aide parce qu'il
**comprime les grandes valeurs** d'une ES à queue lourde, la performance doit croître avec la compression. L'ordre
prédit est : exp(z) < ES² < ES < √ES < log(ES) ≈ DE ≈ rangs. exp(z) est l'exponentielle du z-score de ES, écrêté à
[−5 ; 5]. Les rangs viennent d'un `QuantileTransformer` à sortie uniforme.

**Protocole** : celui de l'analyse principale (toutes bandes, LDS, `StandardScaler` + `LinearSVC`, C par validation
interne groupée), en intra-séance et en inter-sujets. Le z-score, l'écrêtage et les quantiles sont dans le
`Pipeline`, donc ajustés sur le train seulement. Des assertions vérifient que train et test sont disjoints.

**Statistiques** :
- Wilcoxon apparié de chaque feature contre ES, avec correction de Holm sur 6 comparaisons ;
- un test de tendance : ρ de Spearman par sujet entre le niveau de compression et le score ;
- une règle soutenue / contredite / non concluante, fixée à l'avance.

**Contrôle** : ES, log(ES) et DE retrouvent exactement les scores de l'extension 1.

| Feature | Intra-séance | Δ vs ES (sujets > ES) | Inter-sujets | Δ vs ES (sujets > ES) |
|---|---|---|---|---|
| exp(z) | 47,9 ± 8,6 | −5,0 (1/8) | 33,9 ± 1,1 | −1,3 (2/8) |
| ES² | 46,0 ± 9,2 | **−7,0 (0/8)**, p_Holm = 0,047 | 33,6 ± 0,6 | −1,6 (2/8) |
| ES | 52,9 ± 11,3 | réf. | 35,2 ± 4,4 | réf. |
| √ES | 54,9 ± 12,2 | +2,0 (5/8) | 44,1 ± 8,4 | **+8,9 (8/8)**, p_Holm = 0,047 |
| rangs | 56,5 ± 10,9 | +3,6 (5/8) | 42,8 ± 7,4 | **+7,7 (8/8)**, p_Holm = 0,047 |
| log(ES) | 56,5 ± 13,3 | +3,5 (7/8) | 41,2 ± 7,4 | **+6,0 (7/8)**, p_Holm = 0,047 |
| DE | 57,1 ± 11,5 | +4,1 (6/8) | 41,0 ± 5,3 | **+5,8 (8/8)**, p_Holm = 0,047 |

**Verdict pré-enregistré (intra-séance) : non concluante.**
- La tendance est significative : ρ moyen = +0,61, p = 0,031.
- Aucun résultat ne contredit l'hypothèse.
- log(ES), DE et rangs sont à moins de 0,6 point les uns des autres.
- En revanche, aucune feature compressive ne bat ES après correction de Holm (meilleur p_Holm : 0,44).

En inter-sujets, à titre indicatif, les quatre conditions sont remplies : le verdict y est « soutenue »
(ρ = +0,76, p = 0,008).

**Lecture** (`figures/extension2.png`, détails dans `reports/extension2_resultats.md`) :
- **Dilater les grandes valeurs nuit.** En intra-séance, ES² perd 7 points chez les 8 sujets et exp(z) en perd 5. En
  inter-sujets, les deux features dilatantes tombent au hasard.
- **Comprimer aide.** Les rangs, qui ne gardent que l'ordre des valeurs, font aussi bien que log(ES) et DE.
- **Ce qui semble compter est de neutraliser la queue lourde**, et non l'entropie ni la forme exacte du logarithme.
  En inter-sujets, √ES suffit déjà (44,1 %).
- **Limites** : n = 8. Le lissage est placé avant la fonction pour √, ² et log, mais après pour exp et les rangs,
  pour éviter toute fuite. Une seule configuration a été testée.

## 7. Limites

- **n = 8 sujets.** Avec 8 sujets, un écart de 4 points ne peut pas être distingué de 0. Le plus petit p possible
  est 0,0078. Les IC sont larges et une vraie équivalence ne peut pas être démontrée.
- **Confusion classe/temps.** L'ordre des clips est fixe, donc le test porte toujours sur les mêmes 6 films, en fin
  de séance. Une dérive lente (impédance, fatigue) peut être apprise à la place de l'émotion. Ce jeu ne permet pas
  de l'éliminer ; ce biais touche DE et ES de la même façon.
- **Même film pour tous les sujets.** En inter-sujets, le modèle peut reconnaître le film plutôt que l'émotion.
- **Labels au niveau du clip**, sans auto-évaluation exploitable : du bruit d'étiquetage, d'importance inconnue.
- **Lissage non causal** : le LDS et la moyenne glissante utilisent les fenêtres futures du clip de test. C'est
  acceptable hors ligne, comme dans l'article, mais pas pour une interface en temps réel.
- **Pas de nettoyage des artefacts**, faute de règle dans l'article. Les deux features en souffrent, ES davantage.
- **Inter-sujets simplifié** : apprentissage sur une fenêtre sur 2 et grille de C sans 10, pour une question de temps
  de calcul. Ces choix ont été fixés avant les calculs.
- **Estimateurs différents pour DE et ES** (variance du signal filtré contre TFCT) : l'extension mesure ce que cela
  change.
- **Alignement sans triggers** : il a été vérifié par corrélation, à environ une seconde près.
- **Convergence** : en inter-sujets, 1,7 % des ajustements sur ES (4,9 % des ajustements retenus) n'ont pas
  convergé en 10 000 itérations pour C = 1. Ils sont gardés et marqués `converged = False` dans
  `results/j3_inter.csv`. Comme ES y est au niveau du hasard pour toutes les valeurs de C, cela ne change pas la
  conclusion.
- **Causes des écarts non testées une à une** : la part de chaque écart de conception (3 classes, sélection par le
  capteur de pression, artefacts) dans la baisse des scores est une hypothèse. Elle n'a pas été mesurée séparément.

## 8. Conclusion

**Reproduction.** Avec un protocole sans fuite (découpage par clips, réglage par validation interne, mêmes fenêtres
de test, incertitude sur les sujets), l'avantage de DE sur ES est retrouvé **dans le même sens**, mais **plus petit
et non significatif** :
- en intra-séance, DE − ES = +4,1 points (IC [−1,2 ; 8,8], p = 0,20), contre +7,7 dans l'article ;
- DE est au moins égale à ES dans les 18 configurations de bande et de lissage ;
- le classement des bandes (γ en tête, δ et θ en bas) et l'ordre des lissages sont retrouvés ;
- les niveaux absolus sont bien plus bas (57 % sur 3 classes contre 84 % sur 2). Les causes probables sont la tâche
  à 3 classes, l'absence de sélection des passages émotionnels et l'absence de nettoyage des artefacts.

En inter-sujets, aucune feature ne se généralise bien, et ES s'effondre au niveau du hasard.

**Vérification.** Deux pratiques courantes gonflent fortement ces scores :
- choisir C, la bande et le lissage sur le test : +14 points ;
- découper par fenêtres : jusqu'à 100 %.

Le découpage par fenêtres rend aussi l'avantage de DE « significatif » (p = 0,008), alors qu'il ne l'est pas avec
le bon découpage. Un résultat un peu moins bon avec un protocole correct est plus informatif.

**Extension.** Le verdict pré-enregistré est **non concluant** : le gain du logarithme sur ES (+3,5 points) n'est
pas significatif avec 8 sujets. Mais DE et log(ES) donnent les mêmes résultats partout (écart de −2,3 à +2,0
points), et en inter-sujets log(ES) rattrape entièrement DE. L'avantage de DE semble donc tenir à son échelle
logarithmique plutôt qu'à l'entropie elle-même. Pour le confirmer, il faudrait plus de sujets, par exemple le corpus
SEED original (15 sujets).

## Annexe — Reproductibilité

**Environnement.** Python 3.12.4, environnement virtuel `.venv`, Windows 11, i5-1155G7 (4 cœurs, 8 threads),
15,8 Go de RAM. Versions exactes dans `requirements.txt` (vérifiées avec `pip freeze`) :
mne 1.13.2, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, scikit-learn 1.9.1, joblib 1.6.0, matplotlib 3.11.2,
PyYAML 6.0.4, openpyxl 3.1.5, tabulate 0.10.0.

**Graines.** Une graine unique, `seed: 0` (`configs/r1.yaml`), utilisée pour `LinearSVC`, le découpage par fenêtres
(J4a), la validation interne stratifiée de J4a et le bootstrap. Les découpages intra-séance (positions de clips) et
inter-sujets (`LeaveOneGroupOut`, `GroupKFold`) sont déterministes. Deux exécutions donnent des scores identiques :
les DE et ES de l'échelle de baselines, de J3 et de l'extension coïncident exactement.

**Exclusions.** Stimuli 2 et 19, exclus par les auteurs du jeu ; voies M1, M2, VEO et HEO. Aucune session, aucun clip
ni aucune fenêtre n'a été exclu par nous.

**Commandes** (depuis la racine, `.venv\Scripts\python …`) :

| But | Commande | Durée |
|---|---|---|
| Tableau principal (article contre reproduction) | `src\analysis.py main` | ≈ 3 s |
| Tous les tableaux | `src\analysis.py` ; `src\faiblesse.py` ; `src\extension.py --analyse` | ≈ 10 s |
| Une figure du rapport | `src\figures.py <ladder\|bands\|paired\|smoothing\|qc\|leakage\|extension>` | ≈ 3 s |
| Toutes les figures | `src\figures.py all` | ≈ 20 s |
| Tout recalculer depuis les `.cnt` | `src\run_all.py` | ≈ 12 h 30 |
| Extension 2 : tableau et verdict / figure | `src\extension2.py --analyse` ; `src\extension2.py --figure` | ≈ 5 s chacune |
| Extension 2 : calculs (après les features) | `src\extension2.py` | ≈ 3 h 10 |

Ces commandes ont été testées au gel du dépôt : régénérer tous les tableaux et les 7 figures prend 28 s, et les
fichiers obtenus sont identiques octet pour octet à ceux du dépôt.

**Temps de calcul mesurés** (`results/timings.csv`, 4 processus en parallèle) :

| Étape | Durée |
|---|---|
| Features DE et ES, 20 sessions (`features.py`) | ≈ 13 min (≈ 33 s par session) |
| Échelle de baselines (5 modèles × 4 configurations × 20 sessions) | 1 h 38 |
| J3 intra-séance (40 configurations × 20 sessions) | 1 h 44 |
| J4a découpage par fenêtres (4 configurations × 20 sessions) | 1 h 07 |
| J3 inter-sujets (36 configurations × 8 plis) | 6 h 18, dont 3 h 48 pour ES toutes bandes sans lissage |
| J4b extension (intra 21 configurations × 20 sessions ; inter 3 × 8 plis) | 1 h 30 |
| **Total** | **≈ 12 h 30** |

**Traçabilité.** Chaque ligne de `results/*.csv` porte le sujet, la session, la feature, la bande, le lissage, le
modèle, l'hyperparamètre, les scores de validation interne et de test, `converged`, `selected` et une empreinte des
fenêtres de test (`test_ids`). Les prédictions du modèle retenu sont dans `results/preds_*.npz`, avec les indices
des fenêtres de test. Le déroulé des calculs et les incidents sont dans `reports/journal.md`. Les données et les PDF
ne sont pas versionnés (`.gitignore`, `data/README.md`).
