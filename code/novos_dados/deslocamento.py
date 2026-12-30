"""C19, parte 4: tempo e tarifa entre cada cidade absorvida e a nova sede (cenário até 5 mil), na rede de transporte público do IBGE de 2016."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra
B = Path(__file__).resolve().parents[2]; F = B / "processed"
v = pd.read_excel(B / "raw/novos_dados/distancia/ligacoes2016.xlsx", sheet_name="Dicionário de variáveis"); print(v[v.iloc[:, 0].astype(str).str.startswith("VAR")].iloc[:, [0, 1, 4]].to_string())
l = pd.read_excel(B / "raw/novos_dados/distancia/ligacoes2016.xlsx", sheet_name="Base de dados")[["CODMUNDV_A", "CODMUNDV_B", "VAR03", "VAR04", "VAR07"]]; l.columns = ["a", "b", "tarifa", "min", "freq"]; l = l.apply(pd.to_numeric, errors="coerce"); print("ligações", len(l), "sem tempo ou zero:", (~(l["min"] > 0)).sum(), "sem tarifa:", (~(l.tarifa > 0)).sum(), "pares repetidos:", l.duplicated(["a", "b"]).sum())
l = l[(l["min"] > 0) & (l.tarifa > 0)]; N = np.unique(l[["a", "b"]].astype(int)); ix = {c: i for i, c in enumerate(N)}; i, j = l.a.map(ix).values, l.b.map(ix).values; n = len(N)
M = pd.DataFrame(dict(i=np.r_[i, j], j=np.r_[j, i], m=np.r_[l["min"], l["min"]], c=np.r_[l.tarifa, l.tarifa])).sort_values("m").drop_duplicates(["i", "j"]); T = csr_matrix((M.m, (M.i, M.j)), (n, n)); C = dict(zip(zip(M.i, M.j), M.c))
m = pd.read_parquet(F / "fase7/fusao_municipios.parquet"); b = pd.read_parquet(F / "fase7/base_fase7.parquet").set_index("cod_ibge"); x = m[m.ate5mil_papel == "absorvido"][["cod_ibge", "municipio", "uf", "pop2025", "ate5mil_cod_sede", "ate5mil_sede"]].rename(columns={"ate5mil_cod_sede": "cod_sede", "ate5mil_sede": "sede"}).reset_index(drop=True)
la, lo, lb, lp = (np.radians(b.loc[c, k].astype(float).values) for c, k in ((x.cod_ibge, "lat"), (x.cod_ibge, "lon"), (x.cod_sede, "lat"), (x.cod_sede, "lon"))); x["km_reta"] = 2 * 6371 * np.arcsin(np.sqrt(np.sin((lb - la) / 2) ** 2 + np.cos(la) * np.cos(lb) * np.sin((lp - lo) / 2) ** 2))
s = sorted({ix[c] for c in x.cod_sede if c in ix}); dist, pred = dijkstra(T, directed=False, indices=s, return_predecessors=True); q = {c: k for k, c in enumerate(s)}; L = []
for c, d in zip(x.cod_ibge, x.cod_sede):
    if c not in ix or d not in ix or not np.isfinite(dist[q[ix[d]], ix[c]]): L.append((np.nan, np.nan, np.nan)); continue
    k, u, w, e = q[ix[d]], ix[c], 0., 0
    while u != ix[d]: p = pred[k, u]; w += C[(p, u)]; u = p; e += 1
    L.append((dist[k, ix[c]], w, e))
x[["minutos", "tarifa_2016", "trechos"]] = L; ip = pd.read_parquet(F.parent / "interim/ipca_fatores_anuais.parquet").set_index("ano").fator_para_base if (F.parent / "interim/ipca_fatores_anuais.parquet").exists() else None
fator = float(ip[2016]) if ip is not None else np.nan; print("fator IPCA 2016:", fator); x["tarifa_reais_2025"] = x.tarifa_2016 * fator; x.to_csv(B / "processed/novos_dados/deslocamento_municipios.csv", index=False)
o = x[x.minutos.notna()]; w = lambda k: 100 * o.pop2025[k].sum() / o.pop2025.sum(); r = dict(absorvidas=len(x), com_caminho=len(o), pop_coberta_pct=100 * o.pop2025.sum() / x.pop2025.sum(), ligacao_direta=int((o.trechos == 1).sum()), minutos_mediana=o.minutos.median(), minutos_p90=o.minutos.quantile(.9), pop_mais_de_60min_pct=w(o.minutos > 60), pop_mais_de_120min_pct=w(o.minutos > 120), tarifa_mediana_reais_2025=o.tarifa_reais_2025.median(), ida_e_volta_por_morador_mi=2 * (o.tarifa_reais_2025 * o.pop2025).sum() / 1e6, km_reta_mediana=x.km_reta.median(), diretas_minutos_mediana=o.minutos[o.trechos == 1].median(), diretas_minutos_p90=o.minutos[o.trechos == 1].quantile(.9))
pd.Series(r).rename_axis("medida").rename("valor").to_csv(B / "processed/novos_dados/deslocamento_resumo.csv"); print(pd.Series(r).round(2).to_string()); print(o.trechos.value_counts().sort_index().to_dict()); print("km/h em linha reta:", (o.km_reta / o.minutos * 60).describe().round(1).to_dict())
