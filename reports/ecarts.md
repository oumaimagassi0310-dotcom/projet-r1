# Écarts entre l'article et la reproduction (J3)

Article : Duan, Zhu & Lu (2013), « Differential Entropy Feature for EEG-based Emotion Classification », Tableau II,
ligne *Ave.*, colonne *Total* : **DE 84,22 %** contre **ES 76,56 %**.
Reproduction : SEED-GER, intra-séance, 12 clips en apprentissage et 6 en test, lissage LDS, SVM linéaire avec C
choisi par validation interne, accuracy équilibrée, moyenne ± écart-type sur 8 sujets :
**DE 57,1 ± 11,5 %** contre **ES 52,9 ± 11,3 %**.

Tableaux : `results/tables/table_main.md`, `table_de_vs_es.md`, `table_gamma.md`, `table_smoothing.md`.
Figures : `figures/bands.png`, `figures/smoothing.png`, `figures/paired.png`.

## 1. Ce qui est reproduit et ce qui ne l'est pas

| Affirmation de l'article | Article | Reproduction (intra, acc. équilibrée, n = 8) | Statut |
|---|---|---|---|
| DE > ES, toutes bandes, LDS (H1) | +7,7 points | +4,1 points, IC 95 % [−1,2 ; 8,8], 6 sujets sur 8, p = 0,20 | **Même sens, non significatif** |
| DE > ES dans β et γ | +5,3 et +7,2 | +1,6 et +4,5, n.s. | Même sens, non significatif |
| ES ≥ DE dans δ, θ, α | ES devant de 0,5 à 5,7 points | DE devant de 2,4 à 3,0 points, n.s. | **Non reproduit** (sens inverse) |
| γ est la meilleure bande seule (H2) | 84,25 % (γ) | γ 53,1 %, devant β 51,0 % et α 48,8 % | Même classement ; γ − β = +2,2 points, n.s. (p_Holm = 0,92) |
| Toutes bandes ≈ γ | 84,22 contre 84,25 | Total 57,1 contre γ 53,1 | Ici, combiner les bandes aide |
| Lissage : aucun < moyenne glissante < LDS (Tableau IV, DE) | 79,78 < 83,46 < 84,22 | 50,0 < 56,8 < 57,1 | **Même ordre** ; l'écart vient surtout du lissage en lui-même |
| DASM, RASM proches de DE | 80,96 et 83,28 | 53,0 et 53,0 (DE 57,1) | En dessous de DE, comme dans l'article |
| Basses fréquences plus faibles | δ 54,6 %, θ 59,8 % | δ 41,8 %, θ 43,0 % (hasard 33,3 %) | Reproduit |

Sans lissage, l'avantage de DE est du même ordre (+3,7 points, p = 0,20). Avec la moyenne glissante, il est le plus
net : +6,0 points, IC [2,8 ; 9,0], 7 sujets sur 8, p = 0,016 (p_Holm = 0,078 sur les 6 bandes). **Aucune comparaison
DE contre ES ne reste significative après correction de Holm**, sauf δ avec moyenne glissante (p_Holm = 0,047).
Ce dernier résultat est isolé et n'était pas une hypothèse principale.

**Bilan** : la direction « DE ≥ ES » est retrouvée dans 18 configurations sur 18 (accuracy équilibrée), mais avec un
effet de 2 à 6 points, plus petit que dans l'article, et non significatif avec 8 sujets. Les niveaux absolus sont
beaucoup plus bas, ce qu'expliquent en partie les écarts listés ci-dessous.

## 2. Écarts de conception, du plus important au moins important

1. **Données différentes.** L'article utilise ses propres enregistrements : 6 volontaires (3 hommes, 3 femmes),
   2 séances chacun, soit 12 expériences (§II-B). Nous utilisons SEED-GER : 8 sujets du volet allemand, 20
   sessions, 18 clips par session. C'est une réplication *conceptuelle* : la population, les stimuli et le
   matériel sont différents.
2. **3 classes au lieu de 2.** L'article classe positif contre négatif (hasard 50 %). Nous classons négatif, neutre
   et positif (hasard 33,3 %). Les scores ne sont donc pas directement comparables. La figure `bands.png` place les
   deux échelles côte à côte, chacune avec son niveau de hasard.
3. **Sélection des essais.** L'article garde, dans chaque film, les passages où le sujet a signalé une émotion
   (capteur de pression, §II-A et §III-A). SEED-GER fournit un label par clip, appliqué à toutes ses fenêtres. Une partie de nos
   fenêtres ne contient donc probablement pas l'émotion visée, ce qui ajoute du bruit d'étiquetage.
4. **Artefacts.** L'article dit que les artefacts ont été « retirés manuellement ». Nous ne retirons rien, car aucune
   règle n'est donnée. Cela pénalise surtout ES (valeur linéaire, très sensible aux fenêtres extrêmes : asymétrie
   ≈ 169 contre 1,0 pour DE, `notebooks/01_eda.ipynb` §6).
5. **Hyperparamètre C.** L'article ne donne ni C ni sa méthode de réglage. Nous choisissons C par validation interne
   groupée par clip, sur l'apprentissage seul. Si l'article a réglé C (ou la bande, ou le lissage) sur le test, ses
   scores sont optimistes ; J4a mesure ce gain sur nos données.
6. **Découpage.** L'article apprend sur les 8 premiers clips de l'expérience et teste sur les 4 derniers (§III-D).
   Nous gardons le même principe (clips entiers, les premiers en apprentissage, les derniers en test), avec 12 et 6
   clips, comme le découpage fourni avec SEED-GER. L'article a donc moins de données d'apprentissage par expérience.
   Un découpage par fenêtres donnerait des scores beaucoup plus hauts (fuite, voir J4a).
7. **Confusion classe/temps.** L'ordre des clips est le même pour toutes les sessions, donc les clips de test sont
   toujours les 6 derniers. Une partie de ce que le modèle apprend peut être la dérive du signal au cours de
   la séance plutôt que l'émotion (point de vigilance 6 de `carte.md`). Ce biais touche DE et ES de la même façon.
8. **Estimateur de DE.** L'article définit DE par l'Éq. 1 sans dire comment σ² est estimée. Nous utilisons la
   variance du signal filtré (Butterworth d'ordre 4), alors qu'ES vient de la TFCT à 512 points. Une DE calculée
   à partir de la même TFCT (log ES) est testée dans l'extension J4b.
9. **Paramètres du LDS.** L'article ne les donne pas. Nous fixons Q/R = 0,01 à l'avance (gain ≈ 2/21, équivalent
   à une fenêtre de 20 s), sans réglage. Le LDS des auteurs a pu être ajusté, par exemple par EM sur les données.
10. **Paires DASM/RASM.** Le Tableau I liste 27 paires, mais F7–F8 apparaît deux fois. Nous utilisons 26 paires
    distinctes.
11. **Prétraitement.** L'article sous-échantillonne à 200 Hz et ne précise pas de filtre (§III-A). Nous filtrons
    de 1 à 50 Hz, ce qui couvre exactement les 5 bandes de l'article.
12. **Normalisation.** L'article ne dit rien sur la mise à l'échelle. Nous utilisons un `StandardScaler` appris
    sur l'apprentissage seul. Sans mise à l'échelle, la `LinearSVC` sur la DE fournie tombe au niveau du hasard
    (J1 : 34,7 % contre 48,9 % en accuracy équilibrée sur 1_1).

## 3. Contrôle de cohérence avec la DE fournie

Notre DE, lissée par moyenne glissante de 20 s, est comparée à la DE fournie (déjà lissée par les auteurs), clip par
clip (`results/tables/table_qc.md`) :
- corrélation spatiale médiane (entre voies, par fenêtre) de 0,57 à 0,85 selon la session ;
- corrélation temporelle médiane de 0,46 à 0,61.

Les deux DE sont donc cohérentes, sans être identiques : le filtre, l'estimateur et le lissage des auteurs sont
inconnus. Le décalage des horaires est nul ou faible pour le stimulus 1. Pour le stimulus 14, le contrôle grossier
indique parfois des décalages de −19 à −1 s, mais le contrôle clip par clip (`results/j2_qc_alignment_perclip.txt`)
montre des décalages proches de 0 sans dérive. Aucune session n'a été exclue (journal de `protocole.md`).

## 4. Accuracy et accuracy équilibrée

Les durées des clips varient, donc les classes ne sont pas équilibrées en nombre de fenêtres de test : le
classifieur majoritaire obtient 42,9 % d'accuracy sur 1_1, contre 33,3 % d'accuracy équilibrée. Dans les bandes basses
sans lissage, l'accuracy simple favorise même ES (δ : −1,9 point, p_Holm = 0,047), alors que l'accuracy équilibrée
favorise légèrement DE. Ces modèles sont proches du hasard et suivent surtout la classe majoritaire. Le critère
principal reste donc l'**accuracy équilibrée**, comme le prévoit le protocole.

## 5. Inter-sujets (exploratoire)

L'article n'a pas d'analyse inter-sujets ; celle-ci est exploratoire (`protocole.md` §6.2). Découpage
`LeaveOneGroupOut` sur les 8 sujets, SVM linéaire, C ∈ {0,001 ; 0,01 ; 0,1 ; 1} par validation interne groupée par
sujet, apprentissage sur une fenêtre sur 2 (`results/j3_inter.csv`, `results/tables/table_de_vs_es.md`, panneau de
droite de `figures/paired.png`).

| Toutes bandes | DE | ES | DE − ES (points) | IC 95 % | Sujets DE > ES | p (Holm) |
|---|---|---|---|---|---|---|
| Sans lissage | 41,8 ± 6,1 | 33,4 ± 0,1 | +8,4 | [4,7 ; 12,6] | 7/8 | 0,016 (0,047) |
| Moyenne glissante | 42,0 ± 6,6 | 34,7 ± 2,8 | +7,3 | [3,6 ; 10,8] | 7/8 | 0,023 (0,094) |
| LDS | 41,0 ± 5,3 | 35,2 ± 4,4 | +5,8 | [3,4 ; 8,1] | 8/8 | 0,008 (0,047) |

Accuracy équilibrée, %, moyenne ± écart-type sur 8 sujets, hasard 33,3 %.

**Lecture.**
- D'un sujet à l'autre, **les deux features se généralisent mal**. DE reste à 41–42 %, soit 8 points au-dessus du
  hasard, contre 57 % en intra-séance.
- **ES est au niveau du hasard dans toutes les configurations** (33,1 à 35,2 %). Les prédictions sauvegardées
  (`results/preds_j3_inter.npz`) montrent que, sans lissage, le modèle ES prédit presque toujours **une seule
  classe** : de 90 à 100 % des fenêtres de test selon le sujet. Avec le LDS, c'est encore plus de 80 % des fenêtres
  pour 6 sujets sur 8. Son accuracy (≈ 40,6 %) est d'ailleurs exactement celle du classifieur majoritaire. DE
  produit des prédictions plus variées.
- L'écart DE − ES est donc **positif et souvent significatif** (8 sujets sur 8 avec le LDS), mais il ne traduit pas
  une bonne performance de DE. Il vient surtout de **l'effondrement d'ES**. Explication probable : ES est une
  puissance linéaire dont l'échelle varie beaucoup d'un sujet à l'autre (impédance, morphologie) et qui a une queue
  très lourde. Un `StandardScaler` appris sur les 7 sujets d'apprentissage ne corrige ni l'un ni l'autre. Le
  logarithme de DE réduit ces deux problèmes ; l'extension J4b teste ce mécanisme.
- En accuracy simple, l'écart disparaît (de −4,2 à +2,5 points, rien de significatif), car le classifieur constant
  d'ES obtient déjà 40,6 %. C'est un exemple concret de l'intérêt de l'accuracy équilibrée.
- **Temps de calcul** : ES toutes bandes sans lissage a pris 3 h 48 sur 4 cœurs, contre 10 min pour DE. Pour C = 1,
  le SVM linéaire ne converge pas en 10 000 itérations sur ES brute. Ces ajustements non convergés sont marqués
  `converged = False` dans `results/j3_inter.csv`. Ils ont été gardés tels quels, sans changer la grille, pour que
  DE et ES soient réglés de la même façon.

**Limites propres à l'inter-sujets.** Tous les sujets ont vu les mêmes films dans le même ordre : un modèle
inter-sujets peut reconnaître le film plutôt que l'émotion, ce qui le rendrait optimiste. Ici, les scores sont
bas, donc ce biais ne change pas la conclusion. L'apprentissage sur une fenêtre sur 2 et la grille sans C = 10 sont
des simplifications fixées avant les calculs, pour une question de temps.
