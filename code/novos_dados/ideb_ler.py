"""Lê as planilhas oficiais do Ideb 2025 (Inep) e grava uma linha por cidade, rede, etapa e ano. Não cruza com o FPM."""
import sys
from pathlib import Path
import numpy as np, pandas as pd, openpyxl
B = Path(__file__).resolve().parents[2]
def num(v):
    try: return float(str(v).replace(",", ".").rstrip("*").strip())
    except ValueError: return np.nan
def ler(etapa):
    s = openpyxl.load_workbook(B / f"raw/novos_dados/ideb/divulgacao_anos_{etapa}_municipios_2025.xlsx", read_only=True).worksheets[0]; it = s.iter_rows(values_only=True)
    for r in it:
        if r[0] == "SG_UF": h = list(r); break
    j = {k: i for i, k in enumerate(h) if k}; L = []; textos = {}
    for r in it:
        if r[0] is None or not str(r[1] or "").strip().isdigit(): continue
        for a in range(2005, 2026, 2):
            v = [r[j[f"{c}_{a}"]] for c in ("VL_OBSERVADO", "VL_NOTA_MEDIA", "VL_INDICADOR_REND")]
            for x in v:
                if np.isnan(num(x)): textos[str(x)] = textos.get(str(x), 0) + 1
            L.append((int(r[1]), r[0], r[3], etapa, a, *map(num, v)))
    print(etapa, "valores não numéricos:", textos); return pd.DataFrame(L, columns="cod_ibge uf rede etapa ano ideb nota rendimento".split())
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as e: d = pd.concat(e.map(ler, ["iniciais", "finais"]), ignore_index=True)
    assert not d.duplicated(["cod_ibge", "rede", "etapa", "ano"]).any(); d.to_parquet(B / "processed/novos_dados/ideb_longo.parquet"); print(len(d), d.cod_ibge.nunique())
    print(d[d.ideb.notna()].pivot_table(index=["etapa", "rede"], columns="ano", values="ideb", aggfunc="size"))
    q = d.dropna(); print("maior diferença entre Ideb e nota x rendimento:", (q.ideb - q.nota * q.rendimento).abs().max(), "| acima de 0,06:", ((q.ideb - q.nota * q.rendimento).abs() > .06).sum(), "de", len(q)); print(d[["ideb", "nota", "rendimento"]].describe().loc[["min", "max"]])
