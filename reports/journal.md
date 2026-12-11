# Journal de bord — R1 (Duan et al. 2013 sur SEED-GER)

Chronologie des calculs, des décisions et des incidents. Les durées viennent de `results/timings.csv` et des logs
`results/run_*.log`. Machine : i5-1155G7 (4 cœurs), 15,8 Go de RAM, Windows 11, Python 3.12 (`.venv`).

## 2026-12-07

- **J1** : carte de reproductibilité, baseline sur 1_1, lecture des `.cnt`, alignement, ordre des clips. Commit J1.
- **J2** : protocole et configuration commités avant le code. Extraction des features (≈ 33 s par session, 20 sessions),
  contrôles de qualité, notebook d'EDA. Les décalages signalés par le contrôle d'alignement grossier sont des faux
  positifs, comme le montre le contrôle clip par clip (journal de `protocole.md`). Aucune exclusion.
  Échelle de baselines : 98 min, bien plus que prévu (régression logistique sans lissage à C élevé, ≈ 35 s par
  ajustement). Elle a fini à 14 h 25, avant la limite de 15 h 15, donc sans simplification. Commit J2.
- **Points de reprise** : à la demande, les scripts J3, J4a, inter-sujets et extension enregistrent chaque session
  ou chaque pli dans `results/partial/` et reprennent là où ils se sont arrêtés. Ils écrivent aussi leur
  progression dans le log. `results/partial/` est exclu de Git ; seuls les résultats assemblés sont versionnés.
- **J4b, pré-enregistrement** : `reports/extension.md` commité avant tout calcul impliquant log(ES).
- **J3 intra-séance** : 14 h 26 → 16 h 10 (104 min, 20 sessions, 40 configurations, SVM linéaire). Résultat
  principal : DE 57,1 ± 11,5 % contre ES 52,9 ± 11,3 % (accuracy équilibrée, LDS, toutes bandes), +4,1 points,
  p = 0,20. Rien de suspect : les scores DE/ES sont identiques à ceux de l'échelle de baselines (même calcul
  déterministe).
- Figures `bands.png` (libellés qui se chevauchaient, corrigé) et `smoothing.png`. `reports/ecarts.md` rédigé.
  En vérifiant les faits sur l'article dans `carte.md`, trois erreurs du brouillon ont été corrigées : découpage
  8/4 de l'article, capteur de pression, et un filtre 1–75 Hz qui n'était pas vérifié.
- **J4a, découpage par fenêtres** : 16 h 10 → 17 h 17 (67 min). Avec le LDS, DE atteint 100 % : c'est la fuite
  attendue, les 18 clips étant présents des deux côtés. Analyse dans `src/faiblesse.py`, rédaction dans
  `reports/faiblesse.md`. La figure `leakage.png` a été refaite : le gain affiché n'était pas calculé sur la même
  référence que le tableau, et les titres se chevauchaient. Dans le texte, « 54 configurations » a été corrigé en
  « 90 combinaisons ».
- **Extension J4b** : `src/extension.py` est passé aux points de reprise. Le test sur 1_1 prend 6 min, et ses
  scores DE et ES sont identiques à ceux de J3 (70 lignes, mêmes fenêtres de test).
- **J3 inter-sujets** : lancé à 17 h 17. Les 33 premières configurations ont pris environ 70 min. La configuration
  ES toutes bandes sans lissage est très lente : 35 min à plus de 2 h par pli. Pour C = 1, `LinearSVC` n'y converge
  pas en 10 000 itérations (ES brute à queue lourde). Les plis finis sont au niveau du hasard (33–34 %) pour toutes
  les valeurs de C. Décision du groupe : laisser tourner sans simplifier, puis commiter
  J3 intra et J4a sans attendre la fin du calcul inter-sujets.
- **Commits** : « J3: intra-séance (tableau principal, figures, ecarts.md) », puis « J4a: faiblesse testée ».
  Avant chaque commit, on vérifie qu'aucun fichier de `results/partial/` ni de `data/` n'est ajouté (seul
  `data/README.md` est suivi).
- **Pendant le calcul inter-sujets** : une nouvelle attente a été lancée en arrière-plan sur `results/j3_inter.csv`,
  car on ne pouvait pas prouver que l'ancienne était active. Commits J3 intra (95e5923) et J4a (cc3d598), sans
  aucun fichier de `results/partial/` ni de `data/`. Brouillon de `reports/rapport.md` (sections 1 à 5 et 7 ;
  inter-sujets, extension et annexe à compléter). Correction de « volant à pression » en « capteur de pression »
  dans `relecture.md`.
- **J3 inter-sujets terminé** à 23 h 35 (6 h 18 au total). ES toutes bandes : sans lissage 3 h 48, moyenne glissante
  1 h 09, LDS 11 min. L'ancienne attente était en fait active ; les deux attentes se sont terminées normalement.
  Résultat : DE 41,0 ± 5,3 % contre ES 35,2 ± 4,4 % (LDS, toutes bandes). D'après les prédictions sauvegardées, ES
  prédit presque une seule classe. 1,7 % des ajustements ES (4,9 % des ajustements retenus) n'ont pas convergé ;
  ils sont gardés tels quels et marqués `converged = False`. Figure `paired.png` refaite (titres et étiquettes des
  sujets qui se chevauchaient). Section 5 de `ecarts.md` et section 4.3 du rapport rédigées. Commit « J3: inter-sujets ».
- **J4b, calcul de l'extension** lancé le 2026-12-07 à 23 h 36 (`results/run_extension.log`).
- **Contrôle J5 (régénération)** : `analysis.py`, `faiblesse.py` et `figures.py all` régénèrent tous les tableaux et les
  6 figures en 22 s depuis `results/`, sans réentraînement. `git status` ne montre aucune différence : les fichiers
  sont identiques octet pour octet.
- **J4b terminé** le 2026-12-08 à 1 h 06 (intra 56 min, inter 34 min ; aucun pli au-delà de 2 h). Les scores ES et
  DE recalculés sont identiques à ceux de J3. Verdict pré-enregistré sur l'analyse principale : **non concluant**
  (Δ_log = +3,5 points, p = 0,11 ; Δ_reste = +0,6 point, IC [−2,1 ; 3,3]). En inter-sujets (exploratoire), log(ES)
  rattrape DE.
  **Incident** : la première version de `figures/extension.png` moyennait les plis inter-sujets avec les sessions
  intra-séance. Ce défaut a été repéré en comparant la figure au tableau, et la figure est corrigée (filtre
  `split == "intra"`). Le tableau et le verdict n'étaient pas touchés. Résultats ajoutés à `extension.md` sans
  modifier le pré-enregistrement. Commit « J4b ».
- **J5** (2026-12-08) : `requirements.txt` vérifié avec `pip freeze` (identique). Dans le README, durées corrigées
  d'après `results/timings.csv` (≈ 12 h 30 au total, et non ≈ 3 h), reprise via `results/partial/` documentée, et
  commande du notebook ajoutée. Dans `data/README.md`, une taille non vérifiée (« 80 Go ») est remplacée par la
  taille mesurée (≈ 24 Go d'EEG brut). Toutes les commandes du README ont été testées dans PowerShell : 4 commandes
  de tableaux et 7 de figures en 28 s, avec des sorties identiques octet pour octet. `reports/rapport.md` est
  complet (≈ 4 000 mots, plan de la consigne). La relecture croisée par un autre groupe reste à faire : la grille
  est prête. Incidents d'écriture : des antislashs de commandes Windows ont été interprétés comme des caractères de
  contrôle lors de deux modifications par script (README, rapport). C'est corrigé et vérifié : plus aucun caractère
  de contrôle. Commit « J5 ».

## 2026-12-08

- **Nettoyage de l'historique** : les lignes « Co-Authored-By » ont été retirées des messages de commit de `main`
  (`git filter-branch --msg-filter`). Contenu des fichiers, auteurs et dates sont inchangés : `git diff` entre
  l'ancienne et la nouvelle branche est vide. Les identifiants de commit cités dans ce journal ont été mis à jour.

## 2026-12-11 — Extension 2 (fonctions de ES)

- **Git** : tag annoté `v1-rendu` (« Version rendue ») sur `82097d9`, poussé. Tout le travail se fait sur la branche
  `extension2-fonctions-es` ; `main` n'est pas modifiée.
- **Pré-enregistrement** : `reports/extension2.md` commité seul et poussé (`49d1c9d`) avant tout calcul. Il fixe
  7 features, la configuration toutes bandes + LDS, un test de tendance et une règle soutenue / contredite / non
  concluante.
  Deux choix de protocole y sont fixés :
  - √ES et ES² sont calculés avant le LDS, comme log(ES) ;
  - exp et rangs sont appris sur le train, donc faits dans le `Pipeline`, après le LDS.
- **Code** : `src/extension2.py` (nouveau fichier). Il importe `build_X`, `smooth`, `intra_split`, `run_units`,
  `per_subject`, `paired` et `holm`, sans modifier l'ancien code. Ses temps sont écrits dans
  `results/extension2/timings.csv`, pour ne pas toucher à `results/timings.csv`.
  Il vérifie par assertions que train et test sont disjoints (clips en intra, sujets en inter), ainsi que les
  plis internes.
- **Test sur 1_1** : 2 min 19 s pour 7 features. ES, log(ES) et DE redonnent exactement les scores de l'extension 1,
  pour chaque C (écart 0,0), avec les mêmes fenêtres de test. Tout converge.
  Incident : le premier lancement a planté à l'affichage. Le caractère « ≈ » ne passe pas dans une sortie
  redirigée en cp1252. Le calcul était sauvegardé et la relance avec `PYTHONIOENCODING=utf-8` l'a repris.
- **Estimation du temps total** :
  - intra-séance : ≈ 25 min (20 sessions sur 4 cœurs, avec le même ralentissement en parallèle que l'extension 1) ;
  - inter-sujets : ≈ 80 min (11 min par feature dans l'extension 1, × 7), plus si ES² converge mal ;
  - total : ≈ 1 h 45 à 2 h.
- **Calcul complet lancé à 16 h 36, puis arrêté à la demande** peu après 16 h 39. À l'arrêt, 1 session intra
  sur 20 (1_1) était terminée et sauvegardée dans `results/partial/extension2_intra/`. Aucun fichier partiel n'est
  resté à moitié écrit, et aucun processus Python ne tourne encore. Rien n'a été supprimé. La relance reprendra
  à la session suivante.
- **Relance** le 2026-12-11 à la demande. La session 1_1 est reprise depuis `results/partial/`, et la suite du log
  est ajoutée à `results/extension2/run.log`.
- **Calculs terminés** le 2026-12-11 à 22 h 51, sans erreur.
  - Intra-séance : ≈ 28 min (3,3 min avant l'arrêt, 24,9 min après la relance).
  - Inter-sujets : 2 h 39, dont exp(z) 74,5 min, √ES 24,4, ES 18,0, DE 13,0, rangs 12,4, log(ES) 11,2 et ES² 4,4.
  - Total : ≈ 3 h 10. L'estimation de départ (1 h 45 à 2 h) était trop basse, surtout à cause de exp(z) en
    inter-sujets. Aucun pli n'a dépassé 2 h.
- **Contrôle de cohérence** : ES, log(ES) et DE retrouvent exactement les scores de l'extension 1 (intra
  52,9 / 56,5 / 57,1 % ; inter 35,2 / 41,2 / 41,0 %). Toutes les assertions anti-fuite sont passées.
  Convergence : un seul modèle retenu n'a pas convergé (exp(z), session 1_2, C = 10). Il est gardé et marqué.
- **Verdict selon la règle pré-enregistrée** :
  - intra-séance : **non concluante**. La tendance est significative (ρ = +0,61, p = 0,031), il n'y a aucun
    résultat contraire et log(ES), DE et rangs sont à ±0,6 point. Mais aucune feature compressive ne bat ES après
    Holm (meilleur p_Holm 0,44).
  - inter-sujets (indicatif) : **soutenue**.
- **Figure** `figures/extension2.png`. Les couleurs ES, log(ES) et DE sont conservées, et les 4 nouvelles features
  sont en gris foncé, identifiées sur l'axe. Une palette à 7 couleurs échouait au contrôle de lisibilité, parce que
  l'orange de ES et le jaune se confondaient. Première version : l'étiquette « hasard » débordait sur le panneau
  voisin ; c'est corrigé.
- **Rédaction** :
  - `extension2.md` n'est pas modifié depuis le pré-enregistrement : les résultats sont dans
    `reports/extension2_resultats.md`. Le protocole a été suivi sans écart, donc il n'y a pas de section
    « Écarts ».
  - Section 6 bis ajoutée à `rapport.md`, et README complété (commandes, durées mesurées).
  - Les commandes `--analyse` (3,3 s) et `--figure` (4,8 s) régénèrent des fichiers identiques octet pour octet.
