# Réplication conceptuelle : Évaluation de l'entropie différentielle face à l'énergie spectrale pour la reconnaissance d'émotions par EEG (Duan et al., 2013)

**Jalon 1 : Carte de reproductibilité et cadrage du protocole expérimental**

ECUE DMI-BCI — Tuteur : M. Aymen LABIOD
Équipe : HAMDI Hajer, GASSI Oumaima et AKDEN Eda — Promotion 2026-2027

> **Note de version.** Une première version de cette carte avait été rédigée pour le corpus SEED original (15 participants). Le jeu effectivement mis à notre disposition est **SEED-GER** (volet allemand de SEED). Cette version adapte la carte à ces données ; le choix du corpus est à faire valider par l'enseignant.

---

## 0. Nature de la reproduction envisagée

Nous engageons une **réplication conceptuelle**. Les enregistrements privés des six volontaires ainsi que la classification binaire présentés dans l'étude de Duan et al. (2013) ne sont pas accessibles (§II-A et II-B, p. 81). Nous mettons donc à l'épreuve le postulat central des auteurs — la supériorité de l'entropie différentielle (DE) face à l'énergie spectrale (ES) — sur le corpus **SEED-GER**, qui comporte **huit participants** et une tâche de classification à **trois** catégories émotionnelles. On compare donc un **sens d'effet**, et non un chiffre.

## 1. Résultat cible à reproduire

- **Emplacement dans l'article** : Tableau II (p. 83), lignes intitulées *Ave.* (moyenne), colonne *Total* (regroupant les cinq bandes fréquentielles) ; colonne γ pour le profil par bande.
- **Chiffres de référence** : accuracy moyenne de **84,22 %** avec les caractéristiques DE, contre **76,56 %** avec les caractéristiques ES (aussi dans le résumé, p. 81).
- **Protocole original** : classification intra-séance reposant sur un SVM à noyau linéaire ; l'apprentissage s'effectue sur les **huit premiers** extraits vidéo de la séance et l'évaluation porte sur les **quatre derniers** (§III-D, p. 82), après un lissage temporel des variables via un système dynamique linéaire (LDS, fenêtre de 20 s, §III-C, p. 82).
- **Critère de réussite** : l'objectif n'est pas de retrouver ces pourcentages à la décimale près (le jeu de données et le nombre de classes diffèrent), mais de confirmer la hiérarchie globale (**DE > ES**) ainsi que le profil de performance selon les rythmes cérébraux (**prédominance des fréquences hautes**, γ et β).

## 2. Jeu de données mobilisé

- **Désignation et structure** : jeu de données **SEED-GER** (BCMI, Shanghai Jiao Tong University ; volet allemand d'une étude interculturelle). Il rassemble **8 participants** (7 hommes, 1 femme, 20 à 26 ans). Les sujets 1 à 4 ont réalisé **3 sessions**, les sujets 5 à 8 **2 sessions**, soit **20 enregistrements**. Chaque session présente 20 extraits cinématographiques, dont **18 sont exploités** (les stimuli 2 et 19 sont exclus par les auteurs du jeu), répartis équitablement entre trois états émotionnels (**6 positifs, 6 neutres, 6 négatifs**), d'une durée de 97 à 420 s.
- **Format et vérification d'accès** :
  - EEG brut au format `.cnt` (Neuroscan), **62 électrodes**, échantillonné à **1000 Hz** (`German/01-EEG-raw`, 20 fichiers, ≈ 23 Go) ;
  - caractéristiques **DE précalculées** par fenêtres de 1 s et de 4 s (`German/02-EEG-DE-features`, fichiers `.npz`), avec un découpage apprentissage / test déjà fourni ;
  - **aucune caractéristique ES n'est fournie** : elle doit être recalculée à partir de l'EEG brut ;
  - métadonnées dans `German_information.xlsx` (participants, ordre et horaires des clips, labels, ordre des électrodes).
  - Un premier fichier (`eeg_used_1s/1_1.npz`, 8,3 Mo) a été ouvert et inspecté avec succès en Python (`src/explore_data.py`) : 5 bandes × 62 électrodes, 2 410 fenêtres d'apprentissage et 1 100 fenêtres de test. Ces effectifs correspondent aux durées des clips de l'Excel à une exception près : le premier clip (stimulus 1) compte 127 fenêtres au lieu de 131 (2 410 au lieu de 2 414). Toute reconstruction de l'indice de clip à partir de l'Excel doit en tenir compte.
- **Labels** : un label par clip (positif = 1, neutre = 0, négatif = −1), recopié sur toutes les fenêtres du clip. Dans les fichiers de caractéristiques, le label est décalé de +1 (négatif = 0, neutre = 1, positif = 2).
- **Conditions d'utilisation** : accès réservé fourni par l'équipe pédagogique (licence BCMI). Toute diffusion extérieure est proscrite et aucun fichier de données brutes ou prétraitées ne sera intégré au dépôt Git (exclusion prévue dans `.gitignore`).

## 3. Architecture du pipeline expérimental

| Étape du traitement | Article de référence (Duan et al., 2013) | Choix retenu pour notre protocole sur SEED-GER |
|---|---|---|
| **Cohorte et exclusions** | **Décrit.** 6 volontaires (3 hommes, 3 femmes) sur 2 séances, soit 12 enregistrements (§II-B, p. 81). | 8 sujets, 20 enregistrements (3 sessions pour les sujets 1–4, 2 pour les sujets 5–8). 18 clips sur 20, exclusion des stimuli 2 et 19 décidée par les auteurs du jeu. Aucune autre exclusion préalable, sauf anomalie technique documentée. |
| **Unité statistique** | **Incomplet.** Fenêtre temporelle de 1 s sans recouvrement (transformée de Fourier à 512 points, fenêtre de Hanning, §III-B), mais accuracy rapportée par expérience. | Fenêtre de 1 s sans recouvrement pour la classification (≈ 3 510 fenêtres par session). Résultats rapportés **par session puis par sujet** ; le sujet est l'unité de l'incertitude. |
| **Cible et étiquetage** | **Décrit.** Tâche binaire (positif vs négatif), restreinte aux instants où le sujet pressait un capteur de pression (§II-A, §III-A). | Classification à 3 classes (positif, neutre, négatif). L'étiquette du clip s'applique à toutes ses fenêtres. Pas de sélection par capteur de pression (non disponible dans SEED-GER). |
| **Prétraitement** | **Incomplet.** Sous-échantillonnage à 200 Hz et artefacts « retirés manuellement », sans précision sur leur type ni sur la méthode (§III-A). | Lecture des `.cnt` (MNE), filtrage passe-bande 1–50 Hz, sous-échantillonnage à 200 Hz, découpage des 18 clips d'après les horaires de l'Excel. Pas de nettoyage manuel des artefacts. |
| **Variables et mise à l'échelle** | **Décrit** pour les variables : DE et ES sur 5 bandes (δ 1–3, θ 4–7, α 8–13, β 14–30, γ 31–50 Hz) et 62 voies (310 variables), puis lissage LDS sur 20 s (§III-B, III-C). **Absent** pour la normalisation. | **DE et ES recalculées toutes les deux** depuis l'EEG brut, avec exactement les mêmes fenêtres et bandes, pour une comparaison équitable. Contrôle : la DE fournie par SEED-GER étant **déjà lissée** (clip par clip, ≈ 20 s), elle ne sert qu'au contrôle de cohérence, en la comparant à **notre DE lissée** ; elle n'entre pas dans la comparaison DE/ES. Standardisation (`StandardScaler`) ajustée uniquement sur l'apprentissage. Évaluation avec et sans lissage LDS. |
| **Modèles et réglages** | **Incomplet.** SVM linéaire (et kNN) ; paramètre de régularisation C non précisé (§III-D). | Échelle progressive : règle naïve (classe majoritaire), régression logistique, kNN, modèle non linéaire (SVM RBF), puis SVM linéaire (`LinearSVC`). Réglage éventuel de C par validation croisée interne, groupée par clip, sur l'apprentissage seul. |
| **Stratégie de découpage** | **Décrit.** Intra-séance : 8 premiers clips en apprentissage, 4 derniers en test (§III-D). | 1) **Intra-séance** : séparation stricte par clips entiers, **12 premiers clips en apprentissage (4 par classe), 6 derniers en test (2 par classe)**, identique au découpage fourni avec le jeu. 2) **Inter-sujets** : validation croisée groupée par participant (`LeaveOneGroupOut`, 8 plis). |
| **Métrique et synthèse** | **Incomplet.** Accuracy calculée par expérience (un enregistrement ; dans l'article, une « session » désigne un clip, Fig. 1), puis moyennée sur les 12 expériences, sans mesure de dispersion. | **Accuracy équilibrée** (les clips ont des durées inégales : dans le test de la session 1_1, 472 / 353 / 275 fenêtres pour négatif / neutre / positif), plus l'accuracy simple pour la comparaison à l'article. Rapportée par sujet (moyenne et dispersion inter-sujets), avec comparaison **appariée** pli par pli entre DE et ES (test de Wilcoxon). |

## 4. Prévention des fuites de données

Conformément aux recommandations du guide méthodologique, l'unité indépendante est d'abord le **clip vidéo** (au niveau intra-séance), puis le **participant** (au niveau inter-sujets) :

- Aucune fenêtre appartenant à un clip ou à un sujet de test ne peut intégrer l'ensemble d'apprentissage. Une assertion explicite vérifiera la stricte disjonction des identifiants à chaque découpage. Les identifiants sujet, session, clip et fenêtre sont conservés dans toutes les données intermédiaires (les `.npz` fournis ne contiennent pas l'indice de clip : il est reconstruit à partir des durées de l'Excel).
- Le lissage temporel (moyenne glissante ou LDS, 20 s) est appliqué **avant** le `Pipeline`, **clip par clip**, avec des **paramètres fixés à l'avance** : rien n'est appris sur les données, et le lissage ne franchit jamais la frontière entre deux clips, donc jamais celle entre apprentissage et test. Limite assumée : à l'intérieur d'un clip de test, le lissage utilise aussi les fenêtres futures du clip (traitement hors ligne, non causal).
- Les transformations qui apprennent sur les données — centrage-réduction, réduction de dimension éventuelle et modèle — sont encapsulées dans un `Pipeline` scikit-learn, dont les hyperparamètres sont réglés par validation croisée interne groupée par clip, sur l'apprentissage seul.
- **Point de vigilance propre à SEED-GER** : tous les participants ont vu les mêmes clips, dans le même ordre, à chaque session (vérifié en J1 : `src/check_clip_order.py`). En validation inter-sujets, le sujet de test a donc vu les mêmes films que les sujets d'apprentissage : le modèle pourrait reconnaître le film plutôt que l'émotion. Ce point sera discuté, et pourra servir de faiblesse à tester (J4).
- **Point de vigilance : ordre fixe des clips et confusion classe / temps.** L'ordre étant fixe, le test intra-séance porte toujours sur les mêmes 6 films, situés en fin de séance (≈ les 18 dernières minutes). Une dérive lente du signal (impédance des électrodes, fatigue, vigilance) peut donc être confondue avec la classe : le modèle pourrait apprendre « le moment de la séance » plutôt que l'émotion. Ce biais ne peut pas être éliminé avec ce jeu ; il sera discuté dans les limites.

## 5. Première référence (baseline) et coût de calcul

Nous débuterons par l'entraînement d'un SVM linéaire avec paramètres par défaut sur les caractéristiques **DE fournies (déjà lissées)** pour la **première session du sujet 1** (`1_1`), avec le découpage 12 / 6, ainsi qu'une règle naïve (classe majoritaire) pour situer le niveau du hasard. Ce premier test permettra de valider le chargement des matrices, de vérifier l'équilibre des classes et de chronométrer le temps d'exécution sur CPU.

Nous mesurerons ensuite le temps de lecture et de calcul de DE et ES sur **un seul fichier `.cnt`** (≈ 1,2 Go) avant d'étendre le calcul aux 20 enregistrements.

| Mesure | Valeur |
|---|---|
| Baseline sur `1_1` (accuracy, accuracy équilibrée) | Classe majoritaire : **42,9 %** / **33,3 %**. SVM linéaire par défaut (`StandardScaler` + `LinearSVC`, graine 0) : **52,1 %** / **48,9 %**. Sans standardisation : 40,5 % / 34,7 %. Test : 1 100 fenêtres (6 clips), DE fournie 1 s, 310 variables. ⚠ La DE fournie est déjà lissée dans le temps (voir note ci-dessous). Script `src/baseline_j1.py`, résultats `results/j1_baseline_1_1.csv`. |
| Temps d'entraînement sur `1_1` | `LinearSVC` : 0,13 s (prédiction 0,003 s) ; chargement du `.npz` : 0,02 s. |
| Temps de traitement d'un `.cnt` | `1_1.cnt` (1,2 Go) : en-tête 0,5 s ; lecture complète 7,7 s ; sous-échantillonnage à 200 Hz (62 voies) 18,2 s ; script complet avec contrôle d'alignement 37,5 s. Calcul complet DE + ES : à mesurer en J2. Script `src/check_cnt.py`, résultats `results/j1_cnt_check_1_1.json`. |
| Machine | Intel Core i5-1155G7 (4 cœurs, 8 threads), 15,8 Go de RAM, Windows 11 ; Python 3.12.4 (environnement `.venv`), MNE 1.13.2, scikit-learn 1.9.1, numpy 2.5.5. |

**Constats du test de lecture (J1, session `1_1`) :**
- Les `.cnt` contiennent **66 voies** (les 62 de l'Excel + M1, M2, VEO, HEO), à 1000 Hz, durée 4 888,6 s. L'en-tête est atypique : il faut forcer `data_format="int32"` et `recompute_n_samples=True` dans `mne.io.read_raw_cnt`. **Aucun trigger** dans le fichier (table d'événements vide).
- **Alignement** : faute de triggers, nous avons cherché le décalage qui maximise la corrélation entre notre log-puissance par bande et la DE fournie. Le maximum est à **0 s** pour le premier clip d'apprentissage (stimulus 1) et le premier clip de test (stimulus 14). Les horaires de l'Excel sont donc **mesurés depuis le début de l'enregistrement**, à la seconde près (le pic est large, car les features varient lentement).
- **La DE fournie est déjà lissée** : autocorrélation d'une fenêtre à la suivante de 0,998, contre 0,07 pour une DE brute. Le lissage est fait clip par clip (sauts nets aux frontières) et ressemble à une moyenne glissante d'environ 20 s (meilleure correspondance), cohérent avec le LDS de l'article. La baseline ci-dessus est donc une baseline **avec lissage**, pas « sans lissage ».
- **Premier clip raccourci** : dans les 20 sessions, le stimulus 1 compte 127 fenêtres au lieu de 131 s ; les 17 autres clips ont exactement leur durée Excel (d'où 2 410 fenêtres d'apprentissage au lieu de 2 414).
- **Ordre des clips (point de vigilance de la section 4) : confirmé.** Dans les 20 sessions, la suite des labels et la suite des durées de clips (reconstituées à partir des sauts de la DE fournie) sont identiques entre elles et identiques à l'Excel. Tous les sujets, à chaque session, ont vu les mêmes 18 clips dans le même ordre. Cette preuve est indirecte (pas de triggers), mais les durées des clips (de 97 à 420 s) forment une empreinte très spécifique. Script `src/check_clip_order.py`, résultats `results/j1_clip_order.csv`.

## 6. Solution de repli (Plan B)

En cas de difficulté bloquante :
1. **Si le calcul de ES depuis l'EEG brut bloque** (temps, mémoire, lecture des `.cnt`) : demander à l'enseignant le corpus **SEED original**, qui fournit directement DE et ES, ou traiter d'abord un sous-ensemble de sujets.
2. **Si l'exploitation de SEED-GER est impossible** : basculer vers le jeu de données alternatif **FACED** (123 participants, reconnaissance d'émotions par EEG) ou, à défaut, vers un sujet disposant d'un accès direct sans restriction (R7, R9, R10 ou R11).
