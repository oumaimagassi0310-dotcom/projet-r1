Extension 2 — fonctions de ES (toutes bandes, LDS, SVM linéaire). Accuracy équilibrée en % (moyenne ± é.-t. sur 8 sujets) ; Δ = feature − ES en points (IC 95 % bootstrap) ; p de Wilcoxon exact corrigé par Holm sur 6 comparaisons, par découpage.

| Feature   | Intra : score   | Δ vs ES   | IC 95 %        | Sujets > ES   |   p Holm | Inter : score   | Δ vs ES   | IC 95 %      | Sujets > ES   |   p Holm |
|:----------|:----------------|:----------|:---------------|:--------------|---------:|:----------------|:----------|:-------------|:--------------|---------:|
| exp(z)    | 47.9 ± 8.6      | -5.0      | [-7.9 ; -2.2]  | 1/8           |    0.078 | 33.9 ± 1.1      | -1.3      | [-4.8 ; 1.4] | 2/8           |    0.938 |
| ES²       | 46.0 ± 9.2      | -7.0      | [-10.4 ; -3.9] | 0/8           |    0.047 | 33.6 ± 0.6      | -1.6      | [-5.0 ; 0.8] | 2/8           |    0.938 |
| ES        | 52.9 ± 11.3     | réf.      |                |               |          | 35.2 ± 4.4      | réf.      |              |               |          |
| √ES       | 54.9 ± 12.2     | +2.0      | [0.0 ; 4.2]    | 5/8           |    0.586 | 44.1 ± 8.4      | +8.9      | [4.9 ; 13.7] | 8/8           |    0.047 |
| rangs     | 56.5 ± 10.9     | +3.6      | [-0.9 ; 7.7]   | 5/8           |    0.586 | 42.8 ± 7.4      | +7.7      | [3.6 ; 12.5] | 8/8           |    0.047 |
| log(ES)   | 56.5 ± 13.3     | +3.5      | [-1.0 ; 7.7]   | 7/8           |    0.438 | 41.2 ± 7.4      | +6.0      | [2.5 ; 10.7] | 7/8           |    0.047 |
| DE        | 57.1 ± 11.5     | +4.1      | [-1.2 ; 8.8]   | 6/8           |    0.586 | 41.0 ± 5.3      | +5.8      | [3.4 ; 8.1]  | 8/8           |    0.047 |

### Intra-séance (règle formelle)

- Contrôle extension 1 : ES 52.9 (attendu 52.9) OK ; log(ES) 56.5 (attendu 56.5) OK ; DE 57.1 (attendu 57.1) OK
- Tendance : ρ moyen = +0.61 (ρ > 0 chez 6/8 sujets), Wilcoxon p = 0.0312 ; ρ par sujet : [0.85, 0.78, 0.93, 0.89, 0.93, 0.74, 0.0, -0.22]
- (1) tendance significative : True ; (2) une feature compressive bat ES (p_Holm < 0,05) : False ; (3) aucun résultat contraire : True  ; (4) log(ES), DE, rangs à ±2 points : True (loges-de -0.6, loges-rank -0.1, de-rank +0.5)
- **Verdict : NON CONCLUANTE**
- Part des modèles retenus ayant convergé : exp(z) 95 %, ES² 100 %, ES 100 %, √ES 100 %, log(ES) 100 %, DE 100 %, rangs 100 %

### Inter-sujets (à titre indicatif)

- Contrôle extension 1 : ES 35.2 (attendu 35.2) OK ; log(ES) 41.2 (attendu 41.2) OK ; DE 41.0 (attendu 41.0) OK
- Tendance : ρ moyen = +0.76 (ρ > 0 chez 8/8 sujets), Wilcoxon p = 0.0078 ; ρ par sujet : [0.96, 0.74, 0.74, 0.59, 0.73, 0.88, 0.69, 0.73]
- (1) tendance significative : True ; (2) une feature compressive bat ES (p_Holm < 0,05) : True ; (3) aucun résultat contraire : True  ; (4) log(ES), DE, rangs à ±2 points : True (loges-de +0.3, loges-rank -1.6, de-rank -1.9)
- **Verdict : H_comp SOUTENUE**
- Part des modèles retenus ayant convergé : exp(z) 100 %, ES² 100 %, ES 100 %, √ES 100 %, log(ES) 100 %, DE 100 %, rangs 100 %
