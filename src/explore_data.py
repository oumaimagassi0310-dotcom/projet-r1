"""Exploration minimale du jeu SEED-GER (sans charger tous les fichiers).

Usage :
    python src/explore_data.py                       # fichier par défaut : 1_1.npz (DE 1 s)
    python src/explore_data.py --file eeg_used_4s/1_1.npz

1. Liste l'arborescence de data/SEED_GER (noms, tailles), sans __MACOSX ni .DS_Store.
2. Ouvre UN seul fichier de features DE (.npz) et affiche ses variables et dimensions.
3. Affiche les feuilles de German_information.xlsx (métadonnées, labels des clips).

Note : les .npz contiennent des dictionnaires sérialisés avec pickle (format des
auteurs). pickle.loads peut exécuter du code : ne l'utiliser que sur les fichiers
officiels du jeu de données.
"""
from __future__ import annotations

import argparse
import pickle
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "data" / "SEED_GER" / "SEED_GER"
GERMAN = ROOT / "German"
DE_DIR = GERMAN / "02-EEG-DE-features"
IGNORED = {"__MACOSX", ".DS_Store"}


def human(n: int) -> str:
    for unit in ("o", "Ko", "Mo", "Go"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} To"


def dir_size(p: Path) -> int:
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file() and not IGNORED & set(f.parts))


def print_tree(path: Path, prefix: str = "") -> None:
    entries = sorted(e for e in path.iterdir() if e.name not in IGNORED)
    for i, e in enumerate(entries):
        last = i == len(entries) - 1
        branch = "└── " if last else "├── "
        if e.is_dir():
            files = [f for f in e.rglob("*") if f.is_file() and not IGNORED & set(f.parts)]
            print(f"{prefix}{branch}{e.name}/  [{len(files)} fichiers, {human(dir_size(e))}]")
            print_tree(e, prefix + ("    " if last else "│   "))
        else:
            print(f"{prefix}{branch}{e.name}  ({human(e.stat().st_size)})")


def describe(name: str, obj, indent: str = "  ") -> None:
    if isinstance(obj, np.ndarray):
        extra = ""
        if obj.dtype.kind in "iu" or (obj.ndim == 1 and obj.size < 100_000):
            vals, counts = np.unique(obj, return_counts=True)
            if len(vals) <= 20:
                extra = "  valeurs: " + ", ".join(f"{v}:{c}" for v, c in zip(vals, counts))
        elif obj.dtype.kind == "f":
            extra = f"  min={obj.min():.3f} max={obj.max():.3f} mean={obj.mean():.3f}"
        print(f"{indent}{name}: ndarray shape={obj.shape} dtype={obj.dtype}{extra}")
    elif isinstance(obj, dict):
        print(f"{indent}{name}: dict ({len(obj)} clés)")
        for k, v in obj.items():
            describe(str(k), v, indent + "  ")
    else:
        print(f"{indent}{name}: {type(obj).__name__} = {obj!r}"[:200])


def inspect_npz(path: Path) -> None:
    print(f"\n=== Fichier ouvert : {path.relative_to(ROOT)} ({human(path.stat().st_size)}) ===")
    with np.load(path, allow_pickle=False) as npz:
        print("Clés du .npz :", list(npz.keys()))
        for key in npz.keys():
            arr = npz[key]
            # Les dictionnaires des auteurs sont stockés comme octets pickle (dtype S / 0-d)
            if arr.dtype.kind in "SV" or (arr.dtype.kind == "O"):
                obj = pickle.loads(arr.item() if arr.ndim == 0 else arr.tobytes())
                describe(key + " (pickle)", obj)
            else:
                describe(key, arr)


def inspect_info_xlsx(path: Path) -> None:
    print(f"\n=== Métadonnées : {path.name} ===")
    try:
        import pandas as pd
    except ImportError:
        print("  pandas non installé : lecture ignorée.")
        return
    try:
        sheets = pd.read_excel(path, sheet_name=None, header=None)
    except Exception as exc:  # openpyxl absent, etc.
        print(f"  Lecture impossible : {exc}")
        return
    with pd.option_context("display.width", 200, "display.max_columns", 30, "display.max_rows", 60):
        for name, df in sheets.items():
            print(f"\n--- Feuille '{name}' : {df.shape[0]} lignes x {df.shape[1]} colonnes ---")
            print(df.dropna(how="all").to_string(max_rows=60))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default="eeg_used_1s/1_1.npz",
                    help="fichier relatif à 02-EEG-DE-features/ (défaut : eeg_used_1s/1_1.npz)")
    args = ap.parse_args()

    print(f"=== Arborescence de {ROOT} ===")
    print_tree(ROOT)

    raw = sorted((GERMAN / "01-EEG-raw").glob("*.cnt"))
    subjects = sorted({int(p.stem.split("_")[0]) for p in raw})
    print(f"\nEEG brut : {len(raw)} fichiers .cnt, sujets {subjects}")
    for s in subjects:
        sess = [p.stem.split("_")[1] for p in raw if int(p.stem.split("_")[0]) == s]
        print(f"  sujet {s}: sessions {sess}")

    inspect_npz(DE_DIR / args.file)
    inspect_info_xlsx(ROOT / "German_information.xlsx")


if __name__ == "__main__":
    main()
