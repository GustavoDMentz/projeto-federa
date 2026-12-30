"""Compara os pares de cidades estimados entre Estados com os pares reais dos arquivos reduzidos do SIH/SUS (RD, 2024).

Uso: python3 -I code/validacao/sih_pares_reais.py <pasta com as somas por arquivo>      (gerada por sih_baixar.py)

O registro individual não é guardado e os pares não são publicados: fluxos pequenos poderiam identificar pacientes. Saem só medidas de conjunto,
por Estado e por município (totais que o DATASUS já publica)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from federa import config, fase4_sih as I
from federa.fase4_dados import salvar
from federa.fase3_modelos import FXN

b, M, T, Q, H, ign = I.dados(); D = pd.concat(pd.read_parquet(p) for p in sorted(Path(sys.argv[1]).glob("*.parquet"))); c7 = dict(zip(b.cod_ibge // 10, b.cod_ibge)); L = []; add = lambda m, v, n="": L.append(dict(medida=m, valor=float(v), nota=n))
assert D.groupby("uf").mes.nunique().eq(12).all() and D.uf.nunique() == 27, "faltam arquivos"
D["origem"], D["destino"] = (pd.to_numeric(D[k], errors="coerce").map(lambda v: c7.get(v, 5300108 if 530000 <= v < 540000 else np.nan)) for k in ("res", "mov")); D["c"] = D.cx.str.strip().map({"02": "media", "03": "alta"})
add("internações nos arquivos reduzidos", D.n.sum()); add("internações publicadas no TabNet", Q.internacoes.sum()); add("sem município reconhecido", D.n[D.origem.isna() | D.destino.isna()].sum()); add("sem complexidade média ou alta", D.n[D.c.isna()].sum())
D = D.dropna(subset=["origem", "destino", "c"]).astype({"origem": int, "destino": int}); R = D.pivot_table(index=["origem", "destino"], columns="c", values="n", aggfunc="sum", fill_value=0).reset_index(); uf = b.set_index("cod_ibge").uf
for lado, P in (("origem", T), ("destino", Q)):
    for c in ("media", "alta"): d = R.groupby(lado)[c].sum().reindex(P.index).fillna(0) - P[c]; add(f"cidades com total igual ao do TabNet, {lado}, {c} (%)", 100 * (d.abs() < .5).mean()); add(f"soma dos desvios, {lado}, {c}", d.abs().sum())
fora = uf.reindex(R.origem).values != uf.reindex(R.destino).values; O = R[fora].assign(internacoes=lambda t: t.media + t.alta); add("internações em outro Estado, pares reais", O.internacoes.sum()); mg = lambda c: I._margem(b, M, T, Q, c)[0].sum(); add("internações em outro Estado, TabNet", mg("media") + mg("alta"))
nf = dict(zip(b.cod_ibge, pd.cut(b.pop_censo2022, [0, 5000, 10188, 20000, 50000, 1e5, 5e5, np.inf], labels=FXN)))


def antiga():
    """Versão auditada, refeita aqui só para comparar: um ajuste para tudo, corte em 0,05 e fração única de alta complexidade."""
    c = ["media", "alta"]; s = T[c].sub(M.groupby("origem")[c].sum(), fill_value=0).clip(lower=0).sum(axis=1); e = Q[c].sub(M.groupby("destino")[c].sum(), fill_value=0).clip(lower=0).sum(axis=1); s, e = s[s > 0], e[e > 0]; p = b.set_index("cod_ibge"); K = I.ler("matriz_saude_ensino_regic2018"); K = K[K.destino > 0].assign(w=lambda t: t.saude_alta_pct + t.saude_baixa_media_pct).pivot_table(index="origem", columns="destino", values="w", aggfunc="sum").reindex(index=s.index, columns=e.index).fillna(0).to_numpy(); o, d = p.loc[s.index], p.loc[e.index]
    W = (K + 20 * np.exp(-I.hav(o.lon.to_numpy()[:, None], o.lat.to_numpy()[:, None], d.lon.to_numpy()[None], d.lat.to_numpy()[None]) / 60) + 1e-4) * (o.uf.astype(object).to_numpy()[:, None] != d.uf.astype(object).to_numpy()[None])
    for _ in range(200): W *= (s.to_numpy() / W.sum(1))[:, None]; W *= e.to_numpy() * s.sum() / e.sum() / W.sum(0)
    i, j = np.nonzero(W > .05); fa = (T.alta.sum() - M.alta.sum()) / s.sum(); return pd.DataFrame(dict(origem=s.index[i], destino=e.index[j], internacoes=W[i, j])).assign(alta=lambda t: t.internacoes * fa, media=lambda t: t.internacoes * (1 - fa), gestao="não separada")


V = {"versão auditada": antiga(), "corrigida (principal)": I.interestadual(b, M, T, Q)[0], "REGIC pesa 10 vezes mais": I.interestadual(b, M, T, Q, regic=10.)[0], "só distância": I.interestadual(b, M, T, Q, regic=0.)[0], "distância mais curta (30 km)": I.interestadual(b, M, T, Q, km0=30.)[0], "distância mais longa (150 km)": I.interestadual(b, M, T, Q, km0=150.)[0], "pares reais": O.assign(gestao="não separada")}
v = pd.read_parquet(I.RAWD / "sih_valor_medio_2024.parquet").set_index("Complexidade"); cm = (v["Valor total"] / v["Internações"])[["Média complexidade", "Alta complexidade"]].to_numpy(); saldo, E, G = {}, [], []
for n, X in V.items():
    X = X.reset_index(drop=True); m = I.municipios(b, M, X, T, H, cm).set_index("cod_ibge"); _, _, cu = I.custos(b, M, X, T, cm); cu = cu.set_index("cod_ibge"); saldo[n] = pd.DataFrame(dict(bruto=cu.bruto_de_fora_mi - cu.bruto_usado_fora_mi, liquido=cu.liquido_de_fora_mi - cu.liquido_usado_fora_mi, polo=m.papel_internacoes.eq("polo").reindex(cu.index)))
    q = X.merge(O[["origem", "destino", "media", "alta", "internacoes"]], on=["origem", "destino"], how="outer", suffixes=("", "_r")).fillna({k: 0 for k in ("media", "alta", "internacoes", "media_r", "alta_r", "internacoes_r")}); t = O.internacoes.sum(); a = q.internacoes; r = q.internacoes_r; dst = lambda c: q.sort_values(c, ascending=False).drop_duplicates("origem").set_index("origem").destino; rr = O.groupby("origem").internacoes.sum(); k = rr.index[rr >= 10]
    ue = q.assign(uo=uf.reindex(q.origem).values, ud=uf.reindex(q.destino).values).groupby(["uo", "ud"])[["internacoes", "internacoes_r"]].sum(); E.append(dict(matriz=n, no_lugar_certo_pct=100 * np.minimum(a, r).sum() / t, correlacao=np.corrcoef(a, r)[0, 1], principal_destino_certo_pct=100 * (dst("internacoes").reindex(k) == dst("internacoes_r").reindex(k)).mean(), entre_estados_certo_pct=100 * np.minimum(ue.internacoes, ue.internacoes_r).sum() / t, alta_no_lugar_certo_pct=100 * np.minimum(q.alta, q.alta_r).sum() / O.alta.sum(), polos=int(m.papel_internacoes.eq("polo").sum())))
    c = I.custo_porte(I.custos(b, M, X, T, cm)[0]); c = c[(c.faixa == "até 5 mil") & (c.despesa == "internações reais, bruto, principal")].iloc[0]; G.append(dict(matriz=n, diferencial_ate5mil_pct=c.dif_pct, ic_inf=c.ic_inf, ic_sup=c.ic_sup))
S = saldo["pares reais"]; pop = b.set_index("cod_ibge").pop2025; E = pd.DataFrame(E).merge(pd.DataFrame(G), on="matriz")
for c in ("bruto", "liquido"): E[f"saldo_{c}_erro_total_mi"] = [(saldo[n][c] - S[c]).abs().sum() for n in E.matriz]; E[f"saldo_{c}_sinal_trocado"] = [int(((np.sign(saldo[n][c]) != np.sign(S[c])) & (saldo[n][c].abs().add(S[c].abs()) > 1e-6)).sum()) for n in E.matriz]
E["polos_iguais_aos_reais"] = [int((saldo[n].polo & S.polo).sum()) for n in E.matriz]; salvar(E, "sih_validacao_matrizes"); salvar(pd.DataFrame(L), "sih_validacao_totais")
A, N = saldo["versão auditada"], saldo["corrigida (principal)"]; z = b.set_index("cod_ibge"); g = pd.DataFrame(dict(municipio=z.municipio, uf=z.uf, pop2025=z.pop2025, gasto_mi=z.gasto * z.pop2025 / 1e6)).reindex(N.index)
for c in ("bruto", "liquido"): g[f"saldo_{c}_auditado_mi"], g[f"saldo_{c}_corrigido_mi"], g[f"saldo_{c}_pares_reais_mi"] = A[c], N[c], S[c]; g[f"trocou_sinal_{c}"] = np.sign(A[c].round(9)) != np.sign(N[c].round(9)); g[f"mudanca_{c}_pct_gasto"] = 100 * (N[c] - A[c]) / g.gasto_mi
g["material"] = (g.mudanca_bruto_pct_gasto.abs() >= 1) | g.trocou_sinal_bruto | g.trocou_sinal_liquido; salvar(g.reset_index().rename(columns={"index": "cod_ibge"}), "sih_mudancas_municipios")
u = pd.DataFrame({n: (x.bruto.groupby(z.uf.reindex(x.index)).sum()) for n, x in (("auditado_mi", A), ("corrigido_mi", N), ("pares_reais_mi", S))}); salvar(u.rename_axis("uf").reset_index(), "sih_mudancas_estados")
print(pd.DataFrame(L).to_string()); print(E.T.to_string()); print("materiais:", int(g.material.sum()), "| trocam de sinal, bruto:", int(g.trocou_sinal_bruto.sum()), "| líquido:", int(g.trocou_sinal_liquido.sum()))
