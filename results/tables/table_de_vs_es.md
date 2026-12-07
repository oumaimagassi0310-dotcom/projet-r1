DE contre ES, comparaison appariée par sujet (Wilcoxon exact bilatéral, n = 8). diff = DE − ES en points de %, IC 95 % bootstrap sur les sujets ; n_pos = sujets où DE > ES ; Holm sur les 6 configurations de bande d'un même lissage. **H1** = intra, test_bal_acc, lds, total.

| split   | metric       | smoothing   | band   | DE          | ES          |   diff_mean |   ci_low |   ci_high |   n_pos |   n |   p_wilcoxon |   p_holm |
|:--------|:-------------|:------------|:-------|:------------|:------------|------------:|---------:|----------:|--------:|----:|-------------:|---------:|
| intra   | test_bal_acc | none        | delta  | 35.6 ± 1.5  | 35.2 ± 1.8  |         0.4 |     -0.1 |       1   |       6 |   8 |       0.3125 |   0.5859 |
| intra   | test_bal_acc | none        | theta  | 36.0 ± 1.3  | 35.0 ± 1.0  |         1   |      0.4 |       1.5 |       7 |   8 |       0.0234 |   0.1406 |
| intra   | test_bal_acc | none        | alpha  | 37.8 ± 2.0  | 36.9 ± 1.1  |         1   |     -0.5 |       2.3 |       6 |   8 |       0.25   |   0.5859 |
| intra   | test_bal_acc | none        | beta   | 48.6 ± 8.1  | 45.1 ± 8.2  |         3.5 |      1.1 |       5.8 |       6 |   8 |       0.0547 |   0.2188 |
| intra   | test_bal_acc | none        | gamma  | 49.5 ± 9.9  | 45.9 ± 9.1  |         3.6 |      1   |       6.6 |       7 |   8 |       0.0391 |   0.1953 |
| intra   | test_bal_acc | none        | total  | 50.0 ± 9.3  | 46.3 ± 7.9  |         3.7 |      0.5 |       7.2 |       5 |   8 |       0.1953 |   0.5859 |
| intra   | test_bal_acc | movavg      | delta  | 40.8 ± 5.4  | 37.9 ± 4.4  |         2.9 |      1.6 |       4.5 |       8 |   8 |       0.0078 |   0.0469 |
| intra   | test_bal_acc | movavg      | theta  | 40.6 ± 4.5  | 38.8 ± 4.6  |         1.8 |      0   |       3.7 |       6 |   8 |       0.1484 |   0.4453 |
| intra   | test_bal_acc | movavg      | alpha  | 46.1 ± 7.2  | 42.4 ± 4.7  |         3.7 |      0.4 |       7.2 |       6 |   8 |       0.1094 |   0.4375 |
| intra   | test_bal_acc | movavg      | beta   | 50.9 ± 10.0 | 47.6 ± 9.2  |         3.3 |     -2   |       7.5 |       6 |   8 |       0.3125 |   0.4453 |
| intra   | test_bal_acc | movavg      | gamma  | 51.1 ± 13.6 | 47.5 ± 11.1 |         3.5 |     -3   |       9.9 |       7 |   8 |       0.1484 |   0.4453 |
| intra   | test_bal_acc | movavg      | total  | 56.8 ± 9.7  | 50.8 ± 11.0 |         6   |      2.8 |       9   |       7 |   8 |       0.0156 |   0.0781 |
| intra   | test_bal_acc | lds         | delta  | 41.8 ± 5.8  | 38.7 ± 7.9  |         3   |      0.1 |       5.9 |       6 |   8 |       0.1094 |   0.6562 |
| intra   | test_bal_acc | lds         | theta  | 43.0 ± 6.0  | 40.7 ± 7.6  |         2.4 |     -1   |       5.3 |       6 |   8 |       0.1953 |   0.9766 |
| intra   | test_bal_acc | lds         | alpha  | 48.8 ± 8.9  | 45.8 ± 6.4  |         3   |     -1.8 |       8.2 |       5 |   8 |       0.4609 |   0.9766 |
| intra   | test_bal_acc | lds         | beta   | 51.0 ± 13.0 | 49.4 ± 14.0 |         1.6 |     -4   |       6.1 |       6 |   8 |       0.3125 |   0.9766 |
| intra   | test_bal_acc | lds         | gamma  | 53.1 ± 12.4 | 48.7 ± 12.2 |         4.5 |     -1.2 |       9.7 |       6 |   8 |       0.1953 |   0.9766 |
| intra   | test_bal_acc | lds         | total  | 57.1 ± 11.5 | 52.9 ± 11.3 |         4.1 |     -1.2 |       8.8 |       6 |   8 |       0.1953 |   0.9766 |
| intra   | test_acc     | none        | delta  | 36.1 ± 1.8  | 38.0 ± 2.4  |        -1.9 |     -2.6 |      -1.1 |       0 |   8 |       0.0078 |   0.0469 |
| intra   | test_acc     | none        | theta  | 36.1 ± 1.5  | 37.2 ± 2.1  |        -1.1 |     -1.8 |      -0.4 |       2 |   8 |       0.0391 |   0.1953 |
| intra   | test_acc     | none        | alpha  | 38.2 ± 2.8  | 39.6 ± 2.7  |        -1.3 |     -2.9 |      -0.1 |       3 |   8 |       0.1484 |   0.4453 |
| intra   | test_acc     | none        | beta   | 47.4 ± 7.8  | 45.7 ± 7.5  |         1.7 |      0.1 |       3.5 |       5 |   8 |       0.1094 |   0.4375 |
| intra   | test_acc     | none        | gamma  | 48.8 ± 9.7  | 47.2 ± 9.1  |         1.6 |     -0.4 |       4.2 |       5 |   8 |       0.4609 |   0.625  |
| intra   | test_acc     | none        | total  | 49.0 ± 8.9  | 47.1 ± 6.9  |         2   |     -0.6 |       4.9 |       5 |   8 |       0.3125 |   0.625  |
| intra   | test_acc     | movavg      | delta  | 39.4 ± 5.2  | 37.7 ± 4.8  |         1.7 |     -0.2 |       3.4 |       7 |   8 |       0.1094 |   0.5469 |
| intra   | test_acc     | movavg      | theta  | 39.3 ± 4.4  | 38.2 ± 4.4  |         1.1 |     -0.6 |       2.7 |       5 |   8 |       0.3828 |   1      |
| intra   | test_acc     | movavg      | alpha  | 45.2 ± 7.2  | 43.1 ± 4.7  |         2.1 |     -0.7 |       4.6 |       6 |   8 |       0.25   |   1      |
| intra   | test_acc     | movavg      | beta   | 49.4 ± 9.9  | 48.3 ± 10.2 |         1.2 |     -3.8 |       5.4 |       5 |   8 |       0.6406 |   1      |
| intra   | test_acc     | movavg      | gamma  | 51.2 ± 13.4 | 49.7 ± 11.6 |         1.5 |     -4.4 |       7.1 |       5 |   8 |       0.6406 |   1      |
| intra   | test_acc     | movavg      | total  | 56.2 ± 10.3 | 50.8 ± 10.9 |         5.4 |      1.8 |       9   |       7 |   8 |       0.0547 |   0.3281 |
| intra   | test_acc     | lds         | delta  | 39.9 ± 5.5  | 38.2 ± 8.5  |         1.7 |     -1.9 |       5.2 |       6 |   8 |       0.3828 |   1      |
| intra   | test_acc     | lds         | theta  | 41.8 ± 5.6  | 40.1 ± 7.0  |         1.7 |     -1.4 |       4.3 |       6 |   8 |       0.1953 |   0.9766 |
| intra   | test_acc     | lds         | alpha  | 47.7 ± 9.2  | 45.5 ± 6.2  |         2.2 |     -1.7 |       6.2 |       5 |   8 |       0.4609 |   1      |
| intra   | test_acc     | lds         | beta   | 49.3 ± 12.9 | 49.6 ± 14.4 |        -0.3 |     -5.6 |       4.3 |       4 |   8 |       0.9453 |   1      |
| intra   | test_acc     | lds         | gamma  | 53.1 ± 12.5 | 50.3 ± 12.1 |         2.7 |     -1.9 |       7   |       7 |   8 |       0.1484 |   0.8906 |
| intra   | test_acc     | lds         | total  | 56.6 ± 12.1 | 52.9 ± 11.6 |         3.7 |     -1.4 |       8.3 |       6 |   8 |       0.1953 |   0.9766 |