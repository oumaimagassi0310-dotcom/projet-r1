"""Relance tout le projet depuis les .cnt (≈ 12 h 30 sur 4 cœurs ; reprise via results/partial/). Usage : python src/run_all.py [--skip-features]"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable


def run(*args):
    print(">>", " ".join(args), flush=True)
    subprocess.run([PY, *args], cwd=ROOT, check=True)


if __name__ == "__main__":
    if "--skip-features" not in sys.argv:
        run("src/features.py", "--sessions", "all")
    for exp in ("ladder", "intra", "windowsplit", "inter"):
        run("src/experiments.py", exp)
    run("src/extension.py")
    run("src/analysis.py")
    run("src/faiblesse.py")
    run("src/extension.py", "--analyse")
    run("src/figures.py", "all")
    run("notebooks/build_eda.py")
