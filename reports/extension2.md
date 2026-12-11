# Extension 2 (J5b) — Le gain de DE sur ES vient-il de la compression des grandes valeurs ?

*Pré-enregistrement : ce fichier est commité **avant tout calcul** impliquant √ES, ES², exp(z-score de ES) ou les
rangs. Les résultats de l'extension 1 étaient en revanche **connus** (`reports/extension.md`). En intra-séance,
toutes bandes, LDS : ES 52,9 %, log(ES) 56,5 %, DE 57,1 %. En inter-sujets : ES 35,2 %, log(ES) 41,2 %, DE 41,0 %.
Ces trois features sont donc recalculées ici comme **contrôle de cohérence**, et non comme résultats nouveaux. Le
présent fichier ne sera plus modifié. Tout écart au plan sera noté dans la section « Écarts au pré-enregistrement »
ajoutée en bas, et les résultats seront ajoutés dans la section « Résultats » sans modifier ce qui précède.*

## 1. Question et hypothèse

L'extension 1 a montré que DE et log(ES) classent pareil, et que tout l'écart DE − ES se retrouve entre ES et
log(ES). Elle n'a pas dit **pourquoi** le logarithme aide. L'explication proposée était la suivante : ES est une
puissance à queue très lourde (asymétrie ≈ 169 pour γ sur FP1). Après standardisation, quelques fenêtres extrêmes
écrasent alors la variance utile pour un classifieur linéaire. Le logarithme **comprime les grandes valeurs** et
corrige ce problème.

**Question** : le gain de DE sur ES vient-il vraiment de la compression des grandes valeurs ?

On compare sur SEED-GER plusieurs fonctions de ES, de la plus « dilatante » à la plus compressive :

| Niveau de compression | Feature | Définition |
|---|---|---|
| 1 (dilate le plus) | **exp** | exp(z), où z = z-score de ES (moyenne et écart-type du train), écrêté à [−5 ; 5] |
| 2 | **ES²** | carré de ES, valeur par valeur |
| 3 (référence) | **ES** | énergie spectrale, telle quelle |
| 4 | **√ES** | racine carrée de ES, valeur par valeur |
| 5 | **log(ES)** | logarithme népérien de ES, valeur par valeur (comme l'extension 1) |
| 5 | **DE** | entropie différentielle (features principales du projet) |
| 5 | **rangs** | `QuantileTransformer` (sortie uniforme), ajusté sur le train : ne garde que l'ordre des valeurs |

**H_comp** : si le gain vient de la compression, la performance croît avec le niveau de compression. L'ordre
attendu est :

exp < ES² < ES < √ES < log(ES) ≈ DE ≈ rangs.

Les rangs sont la compression extrême : ils suppriment toute information d'échelle, y compris les valeurs extrêmes.
Si H_comp est vraie, ils devraient faire au moins aussi bien que log(ES).

## 2. Protocole (identique à l'analyse principale, `configs/r1.yaml`)

- **Features de base** : les ES et DE déjà calculées dans `data/interim/` (mêmes fenêtres de 1 s, mêmes 5 bandes,
  62 électrodes). Les `.cnt` ne sont pas relus.
- **Configuration unique** : **toutes bandes** (310 variables), lissage **LDS** (Q/R = 0,01), appliqué clip par clip.
- **Modèle** : `Pipeline` → `StandardScaler` → `LinearSVC` (`dual=False`, `max_iter` 10 000, graine 0).
- **Intra-séance** : découpage par clips entiers (positions 1–12 en apprentissage, 13–18 en test). C ∈ {0,001 ;
  0,01 ; 0,1 ; 1 ; 10}, choisi par validation interne à 4 plis groupés par clip (un clip par classe et par pli).
- **Inter-sujets** : `LeaveOneGroupOut` par sujet ; une fenêtre sur 2 en apprentissage ; C ∈ {0,001 ; 0,01 ; 0,1 ; 1},
  choisi par `GroupKFold` à 3 plis groupés par sujet (même protocole que J3 et l'extension 1).
- Mêmes plis, mêmes fenêtres de test et même grille pour les 7 features. Une assertion vérifie que les fenêtres de
  test sont identiques pour toutes les features d'une même unité (session ou sujet).

**Anti-fuite.**
- Le z-score, l'écrêtage et `QuantileTransformer` sont des étapes du `Pipeline`. Ils sont donc ajustés **sur le train
  seulement**, dans chaque pli de la validation interne comme dans l'ajustement final.
  - exp : `StandardScaler` → écrêtage à [−5 ; 5] → exp → `StandardScaler` → `LinearSVC`.
  - rangs : `QuantileTransformer` (sortie uniforme, `n_quantiles` = 1000, sans sous-échantillonnage, graine 0) →
    `StandardScaler` → `LinearSVC`.
- √ES, ES² et log(ES) sont calculés valeur par valeur. Ils n'apprennent rien des données et peuvent donc être
  calculés avant le découpage.
- Des assertions vérifient que train et test sont disjoints : aucun clip commun en intra-séance, aucun sujet commun
  en inter-sujets. Elles vérifient aussi que les plis de validation interne sont disjoints.

**Place du lissage.**
- Pour √ES, ES² et log(ES), la fonction est appliquée **avant** le LDS, comme pour log(ES) dans l'extension 1.
- Pour exp et les rangs, la fonction est apprise sur le train. Elle ne peut donc venir qu'**après** le lissage, qui
  est fait hors du `Pipeline` : le LDS est appliqué à ES, puis la transformation est faite dans le `Pipeline`.
- Cette asymétrie est imposée par la règle anti-fuite. Elle sera discutée dans les limites.

## 3. Métrique et statistiques

- **Accuracy équilibrée** sur les fenêtres de test (hasard = 33,3 %). En intra-séance, on fait la moyenne par sujet
  (session → sujet). En inter-sujets, on a un score par sujet de test. n = 8 sujets.
- Pour chaque feature f ≠ ES : **Δ_f = f − ES**, en points, apparié par sujet. On rapporte :
  - la moyenne ;
  - l'IC 95 % par bootstrap sur les sujets (10 000 tirages, graine 0) ;
  - le nombre de sujets où Δ_f > 0 ;
  - le test de Wilcoxon exact bilatéral ;
  - le p corrigé par **Holm** sur les 6 comparaisons, séparément pour l'intra-séance et l'inter-sujets.
- **Test de tendance (fixé à l'avance)** : pour chaque sujet, on calcule la corrélation de Spearman ρ entre le
  niveau de compression (1 à 5, tableau du §1) et les 7 scores du sujet. On teste ensuite ρ > 0 sur les 8 sujets
  avec un Wilcoxon exact bilatéral contre 0. C'est **un seul test** : il n'est pas corrigé.
- Avec n = 8, le plus petit p de Wilcoxon possible est 0,0078. Après Holm sur 6 comparaisons, une différence n'est
  donc significative que si elle va dans le même sens chez les **8 sujets** ou presque. Les IC sont là pour juger la
  taille des effets.

## 4. Règle de décision (fixée à l'avance)

La règle s'applique **formellement à l'intra-séance** (analyse principale, comme dans l'extension 1). Elle est
appliquée à l'inter-sujets **à titre indicatif**.

| Verdict | Conditions |
|---|---|
| **H_comp soutenue** | (1) ρ moyen > 0 avec p < 0,05 (test de tendance) **et** (2) au moins une feature compressive (√ES, log(ES), DE, rangs) bat ES avec p_Holm < 0,05 **et** (3) aucune comparaison n'est significative (p_Holm < 0,05) dans le sens contraire à l'hypothèse **et** (4) les écarts moyens entre log(ES), DE et rangs, pris deux à deux, valent tous au plus 2 points en valeur absolue |
| **H_comp contredite** | ρ moyen ≤ 0, **ou** au moins une comparaison significative (p_Holm < 0,05) dans le sens contraire : une feature compressive significativement **sous** ES, ou une feature dilatante (ES², exp) significativement **au-dessus** de ES |
| **Non concluante** | tout autre cas, par exemple une tendance positive mais non significative, ou bien (1) à (3) remplies mais (4) non remplie |

Justification de la marge de 2 points : c'est la même marge que dans l'extension 1, soit l'ordre de grandeur des
écarts d'un réglage à l'autre avec 6 clips de test par session.

**Contrôle de cohérence (préalable au verdict).** ES, log(ES) et DE doivent retrouver les scores de l'extension 1, à
0,1 point près. Les valeurs attendues sont, en intra-séance, 52,9 / 56,5 / 57,1 %, et en inter-sujets, 35,2 / 41,2 /
41,0 %. Si ce n'est pas le cas, on cherche la cause avant toute interprétation, et l'écart est noté ci-dessous.

## 5. Ce qui ne changera pas après avoir vu les résultats

Les 7 features et leurs définitions, la configuration (toutes bandes, LDS), le modèle, les grilles, les plis, la
métrique, le test de tendance, la correction de Holm, la marge de 2 points et la règle du §4 restent fixés.
L'inter-sujets et toute analyse ajoutée après coup seront présentés comme exploratoires.

Si un calcul est très long (par exemple ES² qui ne converge pas), rien n'est simplifié en cours de route : les
ajustements non convergés sont gardés et marqués `converged = False`, comme dans J3.
