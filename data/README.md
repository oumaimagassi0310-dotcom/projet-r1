# Données — SEED-GER (non versionnées)

Les données ne sont **pas** dans ce dépôt et ne doivent pas y être ajoutées (licence BCMI : accès réservé au cours, pas de redistribution). Le `.gitignore` exclut tout `data/` sauf ce fichier.

## Obtenir les données
1. Demander l'accès à l'enseignant de l'ECUE (accès fourni pour R1 à R5). Le jeu est distribué par le BCMI (Shanghai Jiao Tong University), qui fait signer un accord de licence : <https://bcmi.sjtu.edu.cn/home/seed/>.
2. Télécharger l'archive **SEED_GER** (l'EEG brut allemand utilisé ici occupe ≈ 24 Go, mesuré sur notre copie).

## Où placer les fichiers
Décompresser pour obtenir exactement cette arborescence (le dossier `__MACOSX` éventuel est ignoré) :

```
data/SEED_GER/SEED_GER/
├── German_information.xlsx          # métadonnées : sujets, ordre et horaires des clips, labels, voies
├── README.pdf
└── German/
    ├── 01-EEG-raw/1_1.cnt … 8_2.cnt                 # 20 fichiers, ≈ 1,2 Go chacun (utilisés)
    ├── 02-EEG-DE-features/eeg_used_1s/*.npz          # DE fournie (contrôle de cohérence seulement)
    ├── 03-Eye-tracking-excel/                        # non utilisé
    └── 04-Eye-tracking-feature/                      # non utilisé
```

Les chemins sont définis dans `configs/r1.yaml` (`paths`).

## Vérifier l'accès
```
.venv\Scripts\python src\explore_data.py       # arborescence + ouverture d'un seul fichier
.venv\Scripts\python src\check_cnt.py          # lecture d'un .cnt (1_1) et alignement
```

## Fichiers produits (aussi hors Git)
`data/interim/features_<session>.npz` : DE et ES (n_fenêtres × 5 bandes × 62 voies) avec les identifiants sujet, session, position du clip, stimulus, label, fenêtre et temps. Produits par `python src/features.py --sessions all` (≈ 11 min, 316 Mo).
