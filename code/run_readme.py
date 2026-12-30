"""Refaz os gráficos do README em relatorios/leiame/. Uso: python3 -I code/run_readme.py (menos de um minuto)"""
import sys, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
from federa import readme_figuras as G

if __name__ == "__main__": G.todas(); print("ok:", len(list(G.FIG.rglob("*.png"))), "gráficos")
