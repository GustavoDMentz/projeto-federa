"""Fase V: os cinco rankings, com intervalos por simulação e sensibilidade. Nenhum resíduo aqui mede qualidade de gestão, e nada é efeito causal."""
from __future__ import annotations
from multiprocessing import get_context
import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from . import fase5_dados as D, fase3_fronteira as F, fase3_incerteza as I3
from .fase3_dados import CONT22, PRE10
from .fase3_modelos import FXN, desenho, faixas

NOMES = {"r1": "IPS original", "r2": "Capacidade fiscal por habitante", "r3": "Desempenho social ajustado pela capacidade fiscal", "r4": "Eficiência técnica estimada", "r5": "Desempenho ajustado pelo uso regional de serviços"}
CLASSES = ["quinto superior, com segurança", "acima do meio", "sem posição definida", "abaixo do meio", "quinto inferior, com segurança"]
_g = {}


def base_rank():
    """Base única da fase: IPS, capacidade, recursos dos moradores, ambiente e papel regional."""
    b = D.base1(); a = D.ler3("base_analise_fase3"); cap, mod = D.capacidade(b); reg = D.regional(cap)
    d = b[["cod_ibge", "municipio", "uf", "regiao", "pop_censo2022"]].merge(b[["cod_ibge", D.IPS]].rename(columns={D.IPS: "ips"}), on="cod_ibge")
    d = d.merge(a[["cod_ibge", "ips_restrito", "servicos", "dim_necessidades", "dim_fundamentos", "dim_oportunidades", "pop2025", "gasto", "g_saude", "pib_pc_m", "renda_mediana_2022", "capital", "lon", "lat", "reg_intermediaria", "reg_imediata", "na_amostra", "lpop"] + CONT22 + PRE10], on="cod_ibge", how="left").merge(cap, on="cod_ibge", how="left").merge(reg, on="cod_ibge", how="left")
    s = pd.read_parquet(D.config.PROCESSED / "fase4" / "sih_municipios.parquet")[["cod_ibge", "pct_fora", "pct_de_fora", "recebe_de_fora", "principal_destino", "papel_internacoes"]]; p = pd.read_parquet(D.config.PROCESSED / "fase4" / "sih_papel_regional.parquet")[["cod_ibge", "papel_regional"]]
    d = d.merge(s, on="cod_ibge", how="left").merge(p, on="cod_ibge", how="left"); r = pd.DataFrame({m["id"]: (m.get("regiao-imediata") or {}).get("regiao-intermediaria", {}).get("id") for m in __import__("json").loads((D.config.RAW / "ibge" / "localidades_municipios.json").read_text())}.items(), columns=["cod_ibge", "ri"])
    d["reg_intermediaria"] = d.reg_intermediaria.fillna(d.cod_ibge.map(r.set_index("cod_ibge").ri)); d["faixa"] = faixas(d).astype(str)
    # R5: do polo sai o gasto municipal com gente de fora; de quem usa o vizinho nada se cobra
    d["recursos_moradores"] = d.capacidade - d.sai_bruto; d["recursos_conta_completa"] = d.capacidade + d.saldo_bruto; d["recursos_so_proprio"] = d.capacidade - d.sai_liquido; d["recursos_tudo"] = d.capacidade + d.saldo_tudo
    return d, mod


# ------------------------------------------------------------- resíduo do IPS
def curva(x, nos):
    """Spline cúbica natural (sem intercepto)."""
    k = np.asarray(nos, float); f = lambda j: (np.maximum(x - k[j], 0) ** 3 - np.maximum(x - k[-1], 0) ** 3) / (k[-1] - k[j]); return np.column_stack([x] + [f(j) - f(len(k) - 2) for j in range(len(k) - 2)])


def residuo(y, x, extra=None, w=None):
    """IPS menos o IPS típico de quem tem os mesmos recursos (curva suave, 4 graus de liberdade); `extra` = outras condições."""
    z = (x - x.mean()) / x.std(); X = np.c_[np.ones(len(y)), curva(z, np.quantile(z, [.05, .275, .5, .725, .95]))]
    if extra is not None: X = np.c_[X, extra]
    sw = np.ones(len(y)) if w is None else np.sqrt(w); b = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]; return y - X @ b


def padrao(M): M = np.asarray(M, float); return (M - M.mean(0)) / np.where(M.std(0) > 0, M.std(0), 1)


def posto(v): return rankdata(-np.asarray(v), method="min")


# ------------------------------------------------------------- sorteios
def _bloco(arg):
    """R1, R2, R3 e R5: um bloco de sorteios. As mesmas contagens e pesos entram nos rankings 1, 3 e 5."""
    sem, n = arg; S, d, ids, amb = _g["S"], _g["d"], _g["ids"], _g["amb"]; rng = np.random.default_rng([D.SEM, 5, sem]); G = pd.factorize(d.reg_intermediaria)[0]; ng = G.max() + 1; o = {k: [] for k in ("r1", "r1_acaso", "r1_pesos", "r2", "r3", "r3_amb", "r5", "Y")}; pos = _g["pos"]
    lc = np.log(d.capacidade.values); ep, gl = d.ep_log.values, d.gl.values; sai, cap = d.sai_bruto.values, d.capacidade.values
    for _ in range(n):
        U = S.acaso(rng); p = S.pesos(rng); w1 = (np.full(3, 1 / 3), np.full((3, 4), .25), S.W)
        def nota(U, p): dd, c, w = p; Q = U * w - S.U0 * S.W; C = S.C + np.stack([Q[:, S.ci == i].sum(1) for i in range(12)], 1); return (C.reshape(-1, 3, 4) * c).sum(2) @ dd
        v = nota(U, p); o["r1"].append(v); o["r1_acaso"].append(S.ips + ((U - S.U0) * S.W).sum(1) / 12); o["r1_pesos"].append(nota(S.U0, p)); o["Y"].append(_g["K"](U)); y = v[pos]
        e = rng.standard_t(gl) * ep; l = lc + e; ww = np.bincount(rng.integers(0, ng, ng), minlength=ng)[G].astype(float); k = ids["r3"]; o["r2"].append(l)
        o["r3"].append(residuo(y[k], l[k], w=ww[k])); o["r3_amb"].append(residuo(y[k], l[k], amb[k], ww[k]))
        q = np.maximum(cap * np.exp(e) - sai * rng.uniform(.5, 1.5), .25 * cap); k = ids["r5"]; o["r5"].append(residuo(y[k], np.log(q[k]), w=ww[k]))
    return {k: np.array(v, "f4") for k, v in o.items()}


def _dea(arg):
    """DEA com 40% dos municípios como referência e os indicadores sorteados de novo (a Fase III mantinha os indicadores fixos)."""
    s, m = arg; X, Y0 = _g["xy"]; Y = _g["Yb"][s]; r = np.random.default_rng([D.SEM, 55, s]).choice(len(X), m, replace=False); return (1 / np.nan_to_num(F.dea(X, Y, r)[0], nan=1.)).astype("f4")          # quem gasta menos que toda a referência fica na fronteira, como na Fase III


def rodar(f, args): 
    with get_context("fork").Pool(4) as p: return p.map(f, args, chunksize=1)


def sorteios(d, B=1000, Bf=200):
    """Devolve as matrizes de sorteios (linhas = sorteios) e os códigos de cada ranking."""
    b = D.base1(); S = D.Sorteio(b); f = d[d.capacidade.notna()].reset_index(drop=True); amb = padrao(f[["lpop"] + CONT22 + PRE10].assign(lpop2=(f.lpop - np.log(20000)) ** 2).fillna(0)); ok = f.ips.notna()
    ids = {"r3": np.flatnonzero(ok & f[["lpop"] + CONT22 + PRE10].notna().all(axis=1)), "r5": np.flatnonzero(ok & f.sai_bruto.notna())}; ids["r3"] = np.flatnonzero(ok); amb_ok = f[["lpop"] + CONT22 + PRE10].notna().all(axis=1).values; f["sai_bruto"] = f.sai_bruto.fillna(0)
    ix = {c: i for i, c in enumerate(S.b.cod_ibge)}; a = I3_amostra(); X, Y0 = F.xy(a); m = a[F.PROD].mean().values; ia = np.array([ix[c] for c in a.cod_ibge]); nm = S.dic
    bl = [(np.flatnonzero((nm.bloco_servicos == q).values), None) for q in ("saude", "educacao", "urbano")]
    def servicos(U): return np.stack([100 * (U[np.ix_(ia, j)] * S.W[j]).sum(1) / S.W[j].sum() for j, _ in bl], 1).astype("f4")
    pos = np.array([ix.get(c, 0) for c in f.cod_ibge]); _g.update(S=S, d=f, ids=ids, amb=np.nan_to_num(amb), pos=pos, K=servicos); nb = 25; r = rodar(_bloco, [(i, B // nb) for i in range(nb)]); M = {k: np.concatenate([x[k] for x in r]) for k in r[0]}
    M["r3_amb"][:, ~amb_ok[ids["r3"]]] = np.nan; cods = {"r1": S.b.cod_ibge.values, "r2": f.cod_ibge.values, "r3": f.cod_ibge.values[ids["r3"]], "r5": f.cod_ibge.values[ids["r5"]], "r4": a.cod_ibge.values}
    _g.update(xy=(X, Y0), Yb=np.maximum(M.pop("Y")[:Bf], .5) / m); M["dea"] = np.stack(rodar(_dea, [(s, int(.4 * len(a))) for s in range(Bf)])); M["sfa"] = _sfa(a, Bf); return M, cods


def I3_amostra(): from . import fase3_dados as D3; return D3.amostra(D3.ler("base_analise_fase3"))


def _sfa(a, Bf):
    """SFA de resultado da Fase III: regiões inteiras reamostradas, modelo reestimado e ineficiência sorteada."""
    n = I3.PRINC["sfa_producao"]; esp = F.especificacoes(a)[n]; m = F.SFA(esp[0], esp[1].values, "exponencial", sinal=esp[2], nomes=list(esp[1].columns)); G = pd.factorize(a.reg_intermediaria)[0]; reg = [np.flatnonzero(G == i) for i in range(G.max() + 1)]
    I3._g["sfa"] = {"p": (esp[0], esp[1].values, esp[2], None, m.t, list(esp[1].columns), reg)}; return np.stack([x[1] for x in rodar(I3._sfa, [(s, "p") for s in range(Bf)])])


# ------------------------------------------------------------- posições e intervalos
def postos(M): return np.stack([rankdata(-v, method="min") for v in M]).astype("f4")


def classe(lo, hi, n):
    """Faixa pelo intervalo de 95% da posição (1 = maior nota) entre n municípios."""
    return np.select([hi <= .2 * n, lo > .8 * n, hi <= .5 * n, lo > .5 * n], [CLASSES[0], CLASSES[4], CLASSES[1], CLASSES[3]], CLASSES[2])


def tabela(cod, escore, R, uf, pref=""):
    """Uma linha por município: posição, intervalo e faixa, no país e no Estado. R = postos nacionais dos sorteios."""
    n = len(cod); t = pd.DataFrame({"cod_ibge": cod, "escore": escore, "posicao": posto(escore).astype(int)}); lo, hi = np.quantile(R, [.025, .975], axis=0); t["pos_inf"], t["pos_sup"], t["pos_mediana"] = np.floor(lo).astype(int), np.ceil(hi).astype(int), np.median(R, axis=0)
    t["municipios"] = n; t["faixa_posicao"] = classe(lo, hi, n); t["prob_top20"], t["prob_top100"], t["prob_quinto_superior"] = (R <= 20).mean(0), (R <= 100).mean(0), (R <= .2 * n).mean(0)
    u = np.asarray(uf); E = {k: np.zeros(n) for k in ("pos_uf", "pos_uf_inf", "pos_uf_sup", "municipios_uf")}; cl = np.empty(n, object)
    for s in np.unique(u):
        i = np.flatnonzero(u == s); k = len(i); Q = np.stack([rankdata(v, method="min") for v in R[:, i]]); a, z = np.quantile(Q, [.025, .975], axis=0); E["pos_uf"][i], E["pos_uf_inf"][i], E["pos_uf_sup"][i], E["municipios_uf"][i] = posto(escore[i]), np.floor(a), np.ceil(z), k; cl[i] = classe(a, z, k) if k >= 5 else "sem ranking estadual"
    for k, v in E.items(): t[k] = v.astype(int)
    t["faixa_posicao_uf"] = cl; return t


def resumo(nome, t, R):
    n = len(t); w = t.pos_sup - t.pos_inf; c = t.faixa_posicao.value_counts(); q = t.posicao <= .2 * n; v = t.posicao <= 20
    return dict(ranking=nome, municipios=n, sorteios=len(R), largura_mediana_pct=100 * w.median() / n, largura_top20=float(w[v].median()), permanencia_quinto_superior=100 * (R[:, q.values] <= .2 * n).mean(), permanencia_top20=100 * (R[:, v.values] <= 20).mean(), correlacao_mediana=float(np.median([spearmanr(x, t.posicao)[0] for x in R[:200]])), candidatos_ao_1o=int((t.pos_inf <= 1).sum()), candidatos_top20=int((t.pos_inf <= 20).sum()), **{k: int(c.get(k, 0)) for k in CLASSES})


def comparar(ranking, variante, base, novo, foco):
    """O que muda na ordem quando se troca uma escolha. base e novo: Series de notas por cod_ibge."""
    x = pd.concat([base.rename("a"), novo.rename("b")], axis=1).dropna(); n = len(x); a, b = posto(x.a), posto(x.b); q = .2 * n; pos = pd.Series(b, index=x.index)
    return dict(ranking=ranking, variante=variante, municipios=n, spearman=spearmanr(a, b)[0], troca_mediana=float(np.median(np.abs(a - b))), troca_mediana_pct=100 * np.median(np.abs(a - b)) / n, no_quinto_superior_nos_dois=100 * ((a <= q) & (b <= q)).sum() / (a <= q).sum(), top20_mantidos=int(((a <= 20) & (b <= 20)).sum()), **{f"pos_{k}": (int(pos[c]) if c in pos.index else pd.NA) for k, c in foco.items()})


FOCO = {"alto_alegre_rs": 4300554, "presidente_lucena": 4315149, "curitiba": 4106902, "porto_alegre": 4314902}


def variantes(d, S):
    """Sensibilidade de cada ranking às escolhas de método."""
    c = lambda v, i=d.cod_ibge: pd.Series(np.asarray(v, float), index=np.asarray(i)); L = []; ips = c(d.ips).dropna(); add = lambda r, n, b, v: L.append(comparar(r, n, b, v, FOCO)); i1 = S.b.cod_ibge.values
    add("r1", "sem os 10 indicadores que se sobrepõem a gasto e renda", ips, c(d.ips_restrito)); sw = S.dic.copy(); u = S.U0; comp = S.C
    rar = sw.indicador.isin(["Homicídios", "Assassinatos de Jovens", "Assassinatos de Mulheres", "Mortes por Acidentes de Transporte", "Suicídios", "Mortalidade Infantil até 5 anos", "Violência Contra Mulheres", "Violência Contra Negros", "Violência Contra Indígenas"]).values
    def refaz(w): return S.C + np.stack([(u * w - u * S.W)[:, S.ci == i].sum(1) for i in range(12)], 1)
    w = np.where(rar, 0, S.W); tot = np.bincount(S.ci, S.W); g = np.bincount(S.ci, w); w = w * (tot / np.where(g > 0, g, 1))[S.ci]; C = refaz(w); C[:, 3] = np.nan; add("r1", "sem eventos raros (mortes violentas, suicídio, mortalidade infantil, violência)", ips, c(np.nanmean(C.reshape(-1, 3, 4), axis=2).mean(1), i1))
    w = (tot / np.bincount(S.ci))[S.ci]; add("r1", "mesmo peso para todos os indicadores do componente", ips, c(refaz(w).mean(1), i1)); add("r1", "mesmo peso para os 57 indicadores", ips, c(np.nanmean(u, 1), i1)); Dm = comp.reshape(-1, 3, 4).mean(2); add("r1", "média geométrica das dimensões (não compensa dimensão fraca)", ips, c(np.exp(np.log(Dm).mean(1)), i1))
    for j, k in enumerate(S.comps): add("r1", "sem o componente " + k, ips, c(np.stack([np.delete(comp[:, 4 * q:4 * q + 4], j - 4 * q, 1).mean(1) if 0 <= j - 4 * q < 4 else comp[:, 4 * q:4 * q + 4].mean(1) for q in range(3)], 1).mean(1), i1))
    add("r1", "pelo resultado típico de outro acaso (mediana dos sorteios)", ips, c(_g["med_acaso"], i1)); cap = c(d.capacidade).dropna()
    alt = {"receita corrente líquida (inclui água, aplicações e contribuições)": "corrente_liquida", "receita corrente bruta": "corrente_bruta", "tributos com esforço médio + transferências": "capacidade_potencial", "só tributos próprios arrecadados": "tributos", "só tributos próprios com esforço médio": "tributos_potencial", "só transferências": "transferencias", "só 2024 e 2025": "capacidade_2024_2025"}
    for n, k in alt.items(): add("r2", n, cap, c(d[k]).dropna())
    f = d[d.ips.notna() & d.capacidade.notna()].reset_index(drop=True); lc = np.log(f.capacidade.values); r3 = c(residuo(f.ips.values, lc), f.cod_ibge); add("r3", "comparado ao IPS original", ips, r3); amb = f[["lpop"] + CONT22 + PRE10].assign(lpop2=(f.lpop - np.log(20000)) ** 2); k = amb.notna().all(axis=1).values; g = f[k].reset_index(drop=True); A = padrao(amb[k]); lg = np.log(g.capacidade.values); uf = pd.get_dummies(g.uf, drop_first=True).values.astype(float)
    add("r3", "+ população", r3, c(residuo(g.ips.values, lg, A[:, [0, -1]]), g.cod_ibge)); r3a = c(residuo(g.ips.values, lg, A), g.cod_ibge); add("r3", "+ população, renda, pobreza, idade, densidade, urbanização e condições de 2010", r3, r3a); add("r3", "+ as mesmas condições e Estado", r3, c(residuo(g.ips.values, lg, np.c_[A, uf]), g.cod_ibge))
    for n, q in (("capacidade: tributos com esforço médio + transferências", "capacidade_potencial"), ("capacidade: receita corrente líquida", "corrente_liquida"), ("capacidade: só tributos próprios", "tributos")): h = f[f[q].gt(0)]; add("r3", n, r3, c(residuo(h.ips.values, np.log(h[q].values)), h.cod_ibge))
    for n, q in (("IPS sem os 10 indicadores sobrepostos", "ips_restrito"), ("serviços municipais no lugar do IPS", "servicos")): add("r3", n, r3, c(residuo(f[q].values, lc), f.cod_ibge))
    h = f[f.sai_bruto.notna()].reset_index(drop=True); r5 = c(residuo(h.ips.values, np.log(np.maximum(h.recursos_moradores, .25 * h.capacidade).values)), h.cod_ibge); add("r5", "comparado ao ranking 3", r3, r5); add("r5", "comparado ao IPS original", ips, r5)
    for n, q in (("conta completa: também soma o que os moradores usam fora", "recursos_conta_completa"), ("só recurso próprio do polo (desconta repasses do SUS)", "recursos_so_proprio"), ("conta completa com escolas e serviços urbanos", "recursos_tudo")): add("r5", n, r5, c(residuo(h.ips.values, np.log(np.maximum(h[q], .25 * h.capacidade).values)), h.cod_ibge))
    add("r5", "comparado só com cidades de uso regional parecido (internações fora e de fora)", r5, c(residuo(h.ips.values, np.log(np.maximum(h.recursos_moradores, .25 * h.capacidade).values), padrao(np.c_[h.pct_fora.fillna(h.pct_fora.median()), h.pct_de_fora.fillna(0), h.pct_fora.fillna(h.pct_fora.median()) ** 2])), h.cod_ibge))
    k = h[["lpop"] + CONT22 + PRE10].notna().all(axis=1).values; hh = h[k].reset_index(drop=True); add("r5", "+ condições sociais, como na variante do ranking 3", r5, c(residuo(hh.ips.values, np.log(np.maximum(hh.recursos_moradores, .25 * hh.capacidade).values), padrao(hh[["lpop"] + CONT22 + PRE10].assign(lpop2=(hh.lpop - np.log(20000)) ** 2))), hh.cod_ibge))
    return L, r3, r3a, r5


def eficiencia_pontual(): return D.ler3("eficiencia_municipios")


def variantes_r4(d):
    e = eficiencia_pontual().set_index("cod_ibge"); pct = lambda v: (rankdata(v) - .5) / len(v); r4 = pd.Series((pct(e.dea_produto) + pct(e.sfa_producao)) / 2 * 100, index=e.index); L = []; add = lambda n, v: L.append(comparar("r4", n, r4, v, FOCO))
    for n, k in (("só DEA (resultado com o mesmo gasto)", "dea_produto"), ("só SFA (resultado, com ambiente e Estado)", "sfa_producao"), ("ordem-m", "ordem_m"), ("DEA: gasto para o mesmo resultado", "dea_insumo"), ("SFA: custo", "sfa_custo"), ("SFA com IPS sem sobreposição", "sfa_ips"), ("SFA sem ambiente", "sfa_sem_ambiente")): add(n, e[k])
    # gasto em saúde sem a parte dos pacientes de fora, como no ranking 5
    a = I3_amostra(); q = a.cod_ibge.map(d.set_index("cod_ibge").sai_bruto).fillna(0).values; a = a.assign(g_saude=np.maximum(a.g_saude - q, .25 * a.g_saude)); a["lsaude"] = np.log(a.g_saude); X, Y = F.xy(a); v = 1 / F.dea(X, Y)[0]; esp = F.especificacoes(a)[I3.PRINC["sfa_producao"]]; s = F.SFA(esp[0], esp[1].values, "exponencial", sinal=1, nomes=list(esp[1].columns)).eficiencia()
    add("DEA e SFA sem o gasto de saúde com gente de fora", pd.Series(pct(v) + pct(s), index=a.cod_ibge.values)); return L, r4, e


def _folga(cv):
    S, B = _g["folga"]; S.cv = cv; n = len(S.ips); v = posto(S.ips) <= 20; rng = np.random.default_rng([D.SEM, 6, int(100 * cv)]); R = postos(np.stack([S.sorteia(rng) for _ in range(B)])); lo, hi = np.quantile(R, [.025, .975], axis=0)
    return dict(folga_dos_pesos_pct=100 * cv, sorteios=B, largura_mediana_pct=100 * np.median(hi - lo) / n, largura_top20=float(np.median((hi - lo)[v])), top20_no_quinto_superior_com_seguranca=int((hi[v] <= .2 * n).sum()), cidades_no_quinto_superior_com_seguranca=int((hi <= .2 * n).sum()))


def folga_dos_pesos(S, B=300):
    """Quanto o intervalo do IPS depende da folga dada aos pesos (coeficiente de variação de 10%, 25% e 50%)."""
    _g["folga"] = (S, B); return pd.DataFrame(rodar(_folga, [.10, .25, .50]))
