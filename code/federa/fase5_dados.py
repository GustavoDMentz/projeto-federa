"""Fase V: dados dos rankings (não altera arquivos das Fases I a IV).

Capacidade fiscal, sorteios do IPS (acaso dos eventos contados e pesos do índice) e recursos disponíveis para os moradores."""
from __future__ import annotations
import re
import numpy as np
import pandas as pd
import statsmodels.api as sm
from . import config, fase3_dados as D3

OUT = config.PROCESSED / "fase5"
SEM = 20261228
IPS, TOT = "ips26__Índice de Progresso Social", "ips26__"
ler3 = D3.ler


def salvar(df, nome):
    OUT.mkdir(parents=True, exist_ok=True); df.to_parquet(OUT / f"{nome}.parquet", index=False); df.to_csv(OUT / f"{nome}.csv", index=False); return df


def ler(nome): return pd.read_parquet(OUT / f"{nome}.parquet")


def base1():
    b = pd.read_parquet(config.PROCESSED / "base_municipal_consolidada.parquet"); b["cod_ibge"] = b.cod_ibge.astype(int); return b


# ------------------------------------------------------------- capacidade fiscal
def deducoes():
    """Deduções da receita por município e ano: conta 1.0 (receita corrente), 1.1 (tributos) e 1.7 (transferências correntes). Valores correntes."""
    r = []
    for a in config.ANOS_FISCAIS:
        d = pd.read_parquet(config.INTERIM / f"siconfi_dca_{a}_long.parquet", columns=["cod_ibge", "coluna", "conta", "valor"], filters=[("anexo_key", "==", "receitas")])
        d = d[d.coluna.str.contains("Dedu", na=False)]; c = d.conta.str.extract(r"^1\.([017])\.0\.0\.00\.0\.0")[0]; d = d[c.notna()].assign(k=c[c.notna()], fundeb=lambda q: q.coluna.str.contains("FUNDEB"))
        d["nome"] = "ded_" + d.k.map({"0": "corrente", "1": "tributos", "7": "transf"}) + np.where(d.fundeb, "_fundeb", "_outras")
        # algumas prefeituras lançam a dedução com sinal negativo: o que importa é o tamanho
        t = d.assign(valor=d.valor.abs()).pivot_table(index="cod_ibge", columns="nome", values="valor", aggfunc="sum"); r.append(t.reset_index().assign(ano=a))
    x = pd.concat(r, ignore_index=True); x["cod_ibge"] = x.cod_ibge.astype(int); return x


def painel():
    """Painel anual por habitante, em reais de 2025, sem 2023 (não há população oficial) e sem as declarações anômalas da Fase II."""
    p = pd.read_parquet(config.PROCESSED / "painel_municipal_anual.parquet"); p["cod_ibge"] = p.cod_ibge.astype(int); f = pd.read_parquet(config.INTERIM / "ipca_fatores_anuais.parquet").set_index("ano").fator_para_base
    an = pd.read_parquet(config.PROCESSED / "fase2" / "declaracoes_anomalas_excluidas.parquet")[["cod_ibge", "ano"]].drop_duplicates().assign(ruim=True)
    p = p[["cod_ibge", "ano", "populacao", "rec_corrente_bruta", "rec_tributaria_propria", "rec_transf_correntes"]].merge(deducoes(), on=["cod_ibge", "ano"], how="left").merge(an, on=["cod_ibge", "ano"], how="left")
    p = p[p.ruim.isna() & p.populacao.gt(0) & p.rec_corrente_bruta.gt(0)].copy(); z = lambda c: p[c].fillna(0)
    p.loc[p.rec_tributaria_propria < 0, "rec_tributaria_propria"] = np.nan
    ft = z("ded_transf_fundeb").where(p.ded_transf_fundeb.notna(), z("ded_corrente_fundeb"))
    v = {"tributos": p.rec_tributaria_propria - z("ded_tributos_outras"), "transferencias": p.rec_transf_correntes - ft - z("ded_transf_outras"), "corrente_liquida": p.rec_corrente_bruta - z("ded_corrente_fundeb") - z("ded_corrente_outras"), "corrente_bruta": p.rec_corrente_bruta}
    v["capacidade"] = v["tributos"] + v["transferencias"]; k = p.ano.map(f) / p.populacao
    return pd.concat([p[["cod_ibge", "ano"]], pd.DataFrame({n: s * k for n, s in v.items()})], axis=1)


def capacidade(b):
    """Uma linha por município: média anual de cada definição e a dispersão entre anos (log, já sem o movimento comum do país)."""
    p = painel(); p = p[p.capacidade.gt(0) & p.tributos.gt(0)]; q = p.capacidade / p.groupby("cod_ibge").capacidade.transform("median"); estranho = (q < 1 / 3) | (q > 3)      # mesma regra da Fase II, agora sobre a capacidade
    salvar(p[estranho].merge(b[["cod_ibge", "municipio", "uf"]], on="cod_ibge").assign(motivo="capacidade do ano abaixo de 1/3 ou acima de 3 vezes a mediana do próprio município"), "anos_fiscais_excluidos"); p = p[~estranho]; g = p.groupby("cod_ibge"); c = g[["tributos", "transferencias", "capacidade", "corrente_liquida", "corrente_bruta"]].mean(); c["anos"] = g.size()
    r = np.log(p.capacidade); r = r - r.groupby(p.ano).transform("median"); s2 = r.groupby(p.cod_ibge).var(); s2m = s2.median(); n = c.anos; d0 = 4
    c["ep_log"] = np.sqrt((d0 * s2m + (n - 1) * s2.fillna(0)) / (d0 + n - 1) / n); c["gl"] = d0 + n - 1
    rec = p[p.ano >= 2024].groupby("cod_ibge").capacidade.mean(); c["capacidade_2024_2025"] = rec
    c = c.reset_index().merge(b[["cod_ibge"]], on="cod_ibge"); pot, m = potencial(c); c["tributos_potencial"] = c.cod_ibge.map(pot); c["capacidade_potencial"] = c.tributos_potencial + c.transferencias
    c["esforco_aparente"] = c.tributos / c.tributos_potencial; return c, m


def potencial(c):
    """Tributos que o município arrecadaria com o esforço médio do país, dadas a sua economia e a sua população (sem efeito de Estado)."""
    a = ler3("base_analise_fase3")[["cod_ibge", "lpop", "ldens", "urb22", "lrenda22", "pobreza22", "pib_pc_m", "capital"]]; v = base1()[["cod_ibge", "vab_agro_real_pc__media_2019_2025", "vab_adm_publica_real_pc__media_2019_2025"]]
    d = c[["cod_ibge", "tributos"]].merge(a, on="cod_ibge").merge(v, on="cod_ibge"); d["lpib"] = np.log(d.pib_pc_m); d["agro"] = d.iloc[:, -3].clip(lower=0) / d.pib_pc_m; d["publico"] = d["vab_adm_publica_real_pc__media_2019_2025"] / d.pib_pc_m; d["lpop2"] = (d.lpop - np.log(20000)) ** 2
    X = ["lpib", "agro", "publico", "lrenda22", "pobreza22", "urb22", "ldens", "lpop", "lpop2"]; d = d.dropna(subset=X); m = sm.OLS(np.log(d.tributos), sm.add_constant(d[X].astype(float))).fit(cov_type="HC1")
    f = np.exp(m.fittedvalues); return pd.Series((f * (d.tributos.sum() / f.sum())).values, index=d.cod_ibge), dict(r2=m.rsquared, n=int(m.nobs), dp_residuo=float(np.sqrt(m.scale)))


# ------------------------------------------------------------- recursos dos moradores (Fase IV)
def regional(cap):
    """Ajuste por habitante: gasto hospitalar municipal com gente de fora (sai) e uso de hospitais municipais de outras cidades (entra)."""
    n = pd.read_parquet(config.PROCESSED / "fase4" / "sih_custo_nao_residentes.parquet"); aj = pd.read_parquet(config.PROCESSED / "fase4" / "sih_custo_ajustado_municipios.parquet"); pop = ler3("base_analise_fase3").set_index("cod_ibge").pop2025
    d = cap[["cod_ibge", "capacidade"]].merge(n, on="cod_ibge").merge(aj, on="cod_ibge"); q = d.cod_ibge.map(pop)
    # mesma escala da Fase IV: gasto ajustado - gasto declarado = (usado fora - de fora) por habitante
    for t, nome in (("bruto", "bruto"), ("liquido", "líquido")):
        tot = d[f"internações reais, {nome}, principal"] - d.gasto; a, u = d[f"{t}_de_fora_mi"], d[f"{t}_usado_fora_mi"]; h = (u - a) * 1e6 / q
        k = np.where(np.abs(h) > 1e-9, tot / h, np.nan); k = pd.Series(k).replace([np.inf, -np.inf], np.nan).fillna(1.); d[f"sai_{t}"], d[f"entra_{t}"] = a * 1e6 / q * k, u * 1e6 / q * k; d[f"saldo_{t}"] = tot
    d["saldo_tudo"] = d["tudo junto, internações reais"] - d.gasto
    return d[["cod_ibge", "parcela_nao_residentes", "sai_bruto", "entra_bruto", "saldo_bruto", "sai_liquido", "entra_liquido", "saldo_liquido", "saldo_tudo"]]


# ------------------------------------------------------------- sorteios do IPS
# indicador -> (exposição, unidade da taxa, distribuição). Exposição em 5 anos, porque o IPS usa médias de 5 anos nesses indicadores.
RAROS = {"Homicídios": ("pop", 1e5, "p"), "Assassinatos de Jovens": ("p15_29", 1e5, "p"), "Assassinatos de Mulheres": ("mulheres", 1e5, "p"), "Mortes por Acidentes de Transporte": ("pop", 1e5, "p"), "Suicídios": ("pop", 1e5, "p"),
         "Mortalidade Infantil até 5 anos": ("nasc", 1e3, "p"), "Mortalidade entre 15 e 50 anos": ("p15_49", 1e5, "p"), "Mortalidades por Doenças Crônicas Não Transmissíveis": ("pop", 1e5, "p"), "Mortalidade Ajustada por Condições Sensíveis à Atenção Primária": ("pop", 1e5, "p"),
         "Hospitalizações por Condições Sensíveis à Atenção Primária": ("pop", 1e5, "p"), "Violência Contra Mulheres": ("mulheres", 1e5, "p"), "Gravidez na Adolescência (<19)": ("nasc", 100, "b"),
         "Abandono no Ensino Fundamental": ("p5_14", 100, "b"), "Abandono no Ensino Médio": ("p15_17", 100, "b"), "Reprovação Escolar no Ensino Médio": ("p15_17", 100, "b"), "Evasão no Ensino Médio": ("p15_17", 100, "b"), "Distorção Idade-Série no Ensino Médio": ("p15_17", 100, "b")}


def _idades(cod):
    """Pessoas-ano aproximadas em 5 anos, do Censo 2022. Crianças de 0 a 4 anos = nascidos em 5 anos."""
    d = pd.read_parquet(config.INTERIM / "sidra_censo2022_idade.parquet", columns=["cod_ibge", "categoria", "valor"]); t = d.assign(cod_ibge=d.cod_ibge.astype(int), i=d.categoria.str.split(" | ", regex=False).str[1], valor=pd.to_numeric(d.valor)).pivot_table(index="cod_ibge", columns="i", values="valor", aggfunc="first").reindex(cod).reset_index(drop=True)
    g = lambda *q: t[[f"{a} a {a + 4} anos" for a in q]].sum(axis=1)
    return pd.DataFrame({"nasc": g(0), "p5_14": 5 * g(5, 10), "p15_17": 5 * .6 * g(15), "p15_29": 5 * g(15, 20, 25), "p15_49": 5 * g(15, 20, 25, 30, 35, 40, 45)})


def risco_de_fundo(y, E, Z):
    """Risco esperado de cada cidade (Estado e porte, regressão de Poisson) e forma da distribuição gama entre cidades (método dos momentos)."""
    m = np.asarray(sm.GLM(y, Z, family=sm.families.Poisson(), offset=np.log(E)).fit().predict(Z, offset=np.zeros(len(E)))); w = m * E; r = y / w; v = np.average((r - 1) ** 2 - 1 / w, weights=w / (1 + w / np.median(w))); return m, 1 / max(v, 1e-3)


class Sorteio:
    """Refaz o IPS sob outro acaso e outros pesos.

    Acaso: para cada taxa, o risco de fundo de cada cidade é estimado com o que se observou nela e em cidades do mesmo Estado e porte
    (Bayes empírico); depois se sorteia uma nova contagem de 5 anos. Pesos: dimensões, componentes e indicadores com variação de `cv`."""
    def __init__(s, b, cv=.25):
        b = b[b[IPS].notna()].reset_index(drop=True); s.b, s.cv = b, cv; s.dic = ler3("ips_dicionario_sobreposicao"); s.U = D3.normalizados(b, s.dic); s.W = s.dic.peso_efetivo.values; s.comps = list(s.dic.componente.unique()); s.ci = s.dic.componente.map({c: i for i, c in enumerate(s.comps)}).values
        s.C = np.c_[tuple(b[TOT + c].values for c in s.comps)]; s.ips = b[IPS].values; s.U0 = s.U.values; e = _idades(b.cod_ibge.values); e["pop"] = 5 * b.pop_censo2022.values; e["mulheres"] = e["pop"] * .515; s.E = e; s.col = {c[7:].strip(): c for c in b.columns if c.startswith(TOT)}; s.mod = {}
        lp = np.log(b.pop_censo2022); Z = pd.get_dummies(b.uf, drop_first=True).astype(float).assign(c=1., l=(lp - lp.mean()).values, l2=((lp - lp.mean()) ** 2).values)
        for k, (ex, un, dist) in RAROS.items():
            x = b[s.col[k]].astype(float).values; E = np.maximum(e[ex].values, 1.); y = x / un * E; m, kap = risco_de_fundo(y, E, Z); s.mod[k] = (y, E, m, kap, un, dist)
    def _norm(s, k, x):
        r = s.dic[s.dic.indicador == k].iloc[0]; hi, lo = r.limite_superior, r.limite_inferior
        if r.transformacao.startswith("cat"): x = np.searchsorted([float(q) for q in r.transformacao.split(":")[1].split(",")], x, side="left") + 0.
        x = np.clip(x, min(hi, lo), max(hi, lo))
        if r.transformacao == "log": x, hi, lo = np.log1p(x), np.log1p(hi), np.log1p(lo)
        return (x - lo) / (hi - lo)
    def acaso(s, rng):
        """Matriz de indicadores (0 a 1) com novas contagens nos indicadores de RAROS."""
        U = s.U0.copy(); nomes = list(s.U.columns)
        for k, (y, E, m, kap, un, dist) in s.mod.items():
            t = rng.gamma(kap + y, 1 / (kap / m + E))
            n = rng.poisson(t * E) if dist == "p" else rng.binomial(np.maximum(E, 1).astype(int), np.clip(t, 0, 1)); den = E if dist == "p" else np.maximum(E, 1).astype(int)
            U[:, nomes.index(k)] = s._norm(k, n / den * un)
        return U
    def pesos(s, rng, cv=None):
        cv = s.cv if cv is None else cv; g = lambda n: rng.gamma(1 / cv ** 2, cv ** 2, n); d = g(3); c = g(12).reshape(3, 4); c /= c.sum(1, keepdims=True); d /= d.sum(); w = s.W * g(len(s.W)); tot = np.bincount(s.ci, s.W); w = w * (tot / np.bincount(s.ci, w))[s.ci]
        return d, c, w
    def sorteia(s, rng, acaso=True, pesos=True, devolve_u=False):
        U = s.acaso(rng) if acaso else s.U0; d, c, w = s.pesos(rng) if pesos else (np.full(3, 1 / 3), np.full((3, 4), .25), s.W); D = U * w - s.U0 * s.W; C = s.C + np.stack([D[:, s.ci == i].sum(1) for i in range(12)], 1)
        v = (C.reshape(-1, 3, 4) * c).sum(2) @ d if pesos else s.ips + D.sum(1) / 12; return (v, U) if devolve_u else v
