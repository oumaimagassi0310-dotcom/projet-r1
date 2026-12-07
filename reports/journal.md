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
  car on ne pouvait pas prouver que l'ancienne était active. Commits J3 intra (3935ea6) et J4a (a549437), sans
  aucun fichier de `results/partial/` ni de `data/`. Brouillon de `reports/rapport.md` (sections 1 à 5 et 7 ;
  inter-sujets, extension et annexe à compléter). Correction de « volant à pression » en « capteur de pression »
  dans `relecture.md`.
- **J3 inter-sujets terminé** à 23 h 35 (6 h 18 au total). ES toutes bandes : sans lissage 3 h 48, moyenne glissante
  1 h 09, LDS 11 min. L'ancienne attente était en fait active ; les deux attentes se sont terminées normalement.
  Résultat : DE 41,0 ± 5,3 % contre ES 35,2 ± 4,4 % (LDS, toutes bandes). D'après les prédictions sauvegardées, ES
  prédit presque une seule classe. 1,7 % des ajustements ES (4,9 % des ajustements retenus) n'ont pas convergé ;
  ils sont gardés tels quels et marqués `converged = False`. Figure `paired.png` refaite (titres et étiquettes des
  sujets qui se chevauchaient). Section 5 de `ecarts.md` et section 4.3 du rapport rédigées. Commit « J3: inter-sujets ».
