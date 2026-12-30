"""Refaz a taxa de saída principal e os custos de padronização com laços simples, sem usar rais_analise.py."""
from collections import defaultdict; from pathlib import Path
import pandas as pd
B = Path(__file__).resolve().parents[2]; v = pd.read_csv(B / "processed/novos_dados/rais_validade_permanentes_municipios.csv"); v = v[v.ate5mil_papel != "sem mudança"]; ok = {c // 10: g for c, g, k in zip(v.cod_ibge, v.ate5mil_cod_sede, v.valida) if k}; ruim = {g for g, k in zip(v.ate5mil_cod_sede, v.valida) if not k}
ADM = {2521, 2522, 2524, 3511, 3513, 3514, 3515}; SAI = {21, 22, 60, 61, 62, 63, 64} | set(range(70, 83)); a = s = 0; R, H = defaultdict(float), defaultdict(float)
for f in sorted((B / "raw/novos_dados/rais").glob("agregado_2024_*.parquet")):
    d = pd.read_parquet(f); d = d[d.mun.isin(ok.keys()) & d.tipo.isin([10, 15, 30, 31])]
    for r in d.itertuples(index=False):
        if r.cbo4 in ADM or r.cbo4 // 100 in (41, 42):
            if r.ativo == 1: a += r.n
            elif r.motivo in SAI: s += r.n
        if r.ativo == 1 and r.cbo4 > 0 and ok[r.mun] not in ruim: R[ok[r.mun], r.cbo4, r.mun] += r.rem; H[ok[r.mun], r.cbo4, r.mun] += r.horas
print("taxa principal", round(100 * s / (a + s), 3), a, s); F = defaultdict(list)
for k in R:
    if H[k] > 0: F[k[:2]].append((k[2], R[k] / H[k], H[k]))
mx = sd = up = 0
for (g, _), L in F.items():
    if len(L) < 2: continue
    m = max(x[1] for x in L); mx += sum((m - x[1]) * x[2] for x in L); q = [x[1] for x in L if x[0] == g // 10]
    if q: sd += sum((q[0] - x[1]) * x[2] for x in L); up += sum(max(q[0] - x[1], 0) * x[2] for x in L)
print("custos em R$ mi: maior", round(13.33 * mx / 1e6, 1), "sede", round(13.33 * sd / 1e6, 1), "sede sem reduzir", round(13.33 * up / 1e6, 1))
