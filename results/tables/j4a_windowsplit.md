Faiblesse 2 — découpage par fenêtres (aléatoire stratifié, 31 % en test, validation interne par fenêtres) contre découpage par clips (12/6, validation interne groupée par clip). Toutes bandes, SVM linéaire, accuracy équilibrée par sujet (%).

| feature   | lissage   | decoupage_clips   | decoupage_fenetres   |   gain_pts | ic95          |   n_pos |   p_wilcoxon |
|:----------|:----------|:------------------|:---------------------|-----------:|:--------------|--------:|-------------:|
| DE        | none      | 50.0 ± 9.3        | 76.4 ± 4.5           |       26.4 | [21.9 ; 30.4] |       8 |       0.0078 |
| DE        | lds       | 57.1 ± 11.5       | 100.0 ± 0.0          |       42.9 | [35.0 ; 49.7] |       8 |       0.0078 |
| ES        | none      | 46.3 ± 7.9        | 64.0 ± 7.9           |       17.7 | [14.6 ; 21.3] |       8 |       0.0078 |
| ES        | lds       | 52.9 ± 11.3       | 97.0 ± 6.5           |       44.1 | [37.6 ; 51.4] |       8 |       0.0078 |