"""Fase VI, análises posteriores à auditoria (correções C11, C12, C15 e C18; achados A05, A07, A09, A10 e N1).

Nada aqui estava previsto no projeto: são análises EXPLORATÓRIAS, feitas depois de ver os resultados. Todas as especificações rodadas são publicadas,
com ou sem significância. A única comparação prevista antes é o salto no limite (`rdd_efeitos`)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from scipy.stats import norm
from . import fase6_dados as D, fase6_rdd as R
from .fase6_analises import _serra, nomes

U = np.log(1.1); FAIXA = np.log((8490, 61128)); RES = ["l_rec", "l_desp", "l_admleg", "l_saude", "l_educ", "l_pessoal", "l_invest"]; PLANO, LC165 = 2018, 2019          # 1º exercício no plano de contas novo; 1º com o coeficiente protegido


def projetar(M, unid, tempo, ano=None, tol=1e-8, passos=3000):
    """Retira efeitos fixos de unidade e de Estado x ano por projeções alternadas; com `ano`, também a reta de cada unidade."""
    M = np.array(M, float); u, t = pd.factorize(unid)[0], pd.factorize(tempo)[0]; nu, nt = np.bincount(u), np.bincount(t); sd = M.std(0) + 1e-15; med = lambda q, n, v: (np.bincount(q, v) / n)[q]
    if ano is not None: x = np.asarray(ano, float); x = x - med(u, nu, x); xx = np.bincount(u, x ** 2); xx[xx == 0] = np.inf
    for _ in range(passos):
        A = M.copy()
        for j in range(M.shape[1]):
            M[:, j] -= med(t, nt, M[:, j]); M[:, j] -= med(u, nu, M[:, j])
            if ano is not None: M[:, j] -= (np.bincount(u, x * M[:, j]) / xx)[u] * x
        if (np.abs(M - A) / sd).max() < tol: return M
    raise RuntimeError("projeção não convergiu")


def estimar(d, y, unid="cod_ibge", tempo="g", tendencia=False, gl=6, grupo="cod_ibge", t="t", z="z", ctrl=()):
    """Efeito de 10% a mais de FPM (dente de serra como instrumento). `unid` define o efeito fixo; `grupo`, o agrupamento do erro. Também o p por troca de sinais entre Estados (poucos grupos)."""
    q = d[np.isfinite(d[[y, t, z]].astype(float)).all(axis=1)]; q = q[q.groupby(unid)[y].transform("size") > (2 if tendencia else 1)]; M = projetar(np.column_stack([q[y].astype(float), q[t], q[z], R.spline(q.lp, gl)] + [q[c] for c in ctrl]), q[unid], q[tempo], q.ano if tendencia else None)
    X, Z = M[:, [1, *range(3, M.shape[1])]], M[:, 2:]; b, V = R.mqo_grupo(M[:, 0], X, q[grupo].values, None, Z); b1, V1 = R.mqo_grupo(M[:, 1], Z, q[grupo].values); e, s = 100 * U * b[0], 100 * U * V[0, 0] ** .5
    W = np.linalg.qr(M[:, 3:])[0]; r = lambda v: v - W @ (W.T @ v); sc = np.bincount(pd.factorize(q.uf)[0], r(M[:, 0]) * r(M[:, 2])); g = np.random.default_rng(20261229).choice([-1, 1], (4999, len(sc))); p = (1 + (np.abs(g @ sc) >= abs(sc.sum()) - 1e-12).sum()) / 5000
    return dict(efeito_10pct=e, ep=s, ic_inf=e - 1.96 * s, ic_sup=e + 1.96 * s, p_valor=2 * norm.sf(abs(e / s)), p_sinais_por_estado=p, F_primeiro_estagio=b1[0] ** 2 / V1[0, 0], n=len(q), municipios=q.cod_ibge.nunique())


def base():
    f = _serra(D.ler("base_fiscal")); f["g"] = f.uf + f.ano.astype(str); f = f[f.groupby("cod_ibge").lp.transform("mean").between(*FAIXA)].copy(); f["ri"] = f.reg_intermediaria.astype("Int64").astype(str); f["ri_ano"] = f.ri + "_" + f.ano.astype(str)
    c = D.ler("coeficientes_tcu"); f = f.merge(c[["cod_ibge", "ano", "coef_tcu"]], on=["cod_ibge", "ano"], how="left"); f["t_tcu"] = np.log(f.coef_tcu); f["periodo"] = np.where(f.ano < LC165, "2014-18", "2019-22"); f["mun_periodo"] = f.cod_ibge.astype(str) + f.periodo
    p = pd.read_parquet(D.config.PROCESSED / "painel_municipal_anual.parquet", columns=["cod_ibge", "ano", "desp_total_liq", "desp_intra_liq", "desp_total_exceto_intra_liq"]); p["cod_ibge"] = p.cod_ibge.astype(int); a = D.contas_2014_2018().reindex(columns=p.columns); v = pd.concat([p[p.ano >= 2019], a])
    f = f.merge(v, on=["cod_ibge", "ano"], how="left"); x = (f.desp_total_liq - f.desp_intra_liq.fillna(0)) / f.desp_total_exceto_intra_liq; f["l_desp_natureza"] = f.l_desp + np.log(x.where(x.between(.5, 2)))       # a mesma despesa somada por natureza (Anexo I-D), não por função (I-E)
    f["protegida"] = f.groupby("cod_ibge").situacao.transform(lambda s: (s == "acima").any()); return f


def familia(f):
    """Todas as especificações da comparação da cidade com ela mesma."""
    E = [("nível", "Versão auditada: 2014 a 2022", f, {}), ("tempo", "Região intermediária por ano", f, dict(tempo="ri_ano")), ("tendência", "Reta própria de cada cidade", f, dict(tendencia=True)), ("período", "Efeito fixo por cidade e período (só dentro dos períodos)", f, dict(unid="mun_periodo")),
         ("período", "Só 2014 a 2018", f[f.ano < LC165], {}), ("período", "Só 2019 a 2022", f[f.ano >= LC165], {}), ("tendência", "2014 a 2018 com reta própria", f[f.ano < LC165], dict(tendencia=True)), ("período", "Só 2014 a 2017 (plano de contas antigo)", f[f.ano < PLANO], {}), ("período", "Só 2018 a 2022 (plano de contas novo)", f[f.ano >= PLANO], {}),
         ("curva", "Curva da população com 4 graus", f, dict(gl=4)), ("curva", "Curva da população com 10 graus", f, dict(gl=10)), ("curva", "Curva da população com 20 graus", f, dict(gl=20)), ("curva", "20 graus e reta própria", f, dict(gl=20, tendencia=True)),
         ("amostra", "Sem o primeiro limite", f[f.i_limite > 0], {}), ("amostra", "Só o primeiro limite", f[f.i_limite == 0], {}), ("amostra", "Sem cidades protegidas pela LC 165 (diagnóstico: seleção depois do fato)", f[~f.protegida], {}), ("medida", "Coeficiente oficial do TCU", f, dict(t="t_tcu")),
         ("inferência", "Erro agrupado por região intermediária", f, dict(grupo="ri")), ("inferência", "Erro agrupado por Estado", f, dict(grupo="uf"))] + [("amostra", f"Sem {a}", f[f.ano != a], {}) for a in D.ANOS_FISCAIS]
    L = [dict(tipo=k, especificacao=n, variavel=y, nome=nomes(y), carater="exploratória", **estimar(d, y, **o)) for k, n, d, o in E for y in (RES if k in ("nível", "período", "tendência") else ["l_rec", "l_desp"])]
    L += [dict(tipo="medida", especificacao=n, variavel="l_desp_natureza", nome="Despesa somada por natureza", carater="exploratória", **estimar(f, "l_desp_natureza", **o)) for n, o in (("Despesa por natureza: 2014 a 2022", {}), ("Despesa por natureza: só dentro dos períodos", dict(unid="mun_periodo")))]
    return pd.DataFrame(L)


def entre_periodos(f):
    """Separa a variação dentro de cada período da variação entre as médias dos dois, para a divisão em 2019 e para cortes vizinhos."""
    L = []
    for corte in (2016, 2017, 2018, 2019, 2020, 2021):
        q0 = f.assign(per=(f.ano >= corte).astype(int)); q0["up"] = q0.cod_ibge.astype(str) + "_" + q0.per.astype(str)
        for y in (RES if corte == LC165 else ["l_rec", "l_desp"]):
            d = estimar(q0, y, unid="up"); q = q0[np.isfinite(q0[y])]; m = q.groupby(["cod_ibge", "per"]).agg(y=(y, "mean"), t=("t", "mean"), z=("z", "mean"), lp=("lp", "mean"), uf=("uf", "first")).reset_index(); m = m[m.groupby("cod_ibge").per.transform("size") == 2]; e = estimar(m.assign(g=m.uf + m.per.astype(str), ano=m.per), "y")
            L.append(dict(corte=corte, variavel=y, nome=nomes(y), conjunto=estimar(f, y)["efeito_10pct"], dentro=d["efeito_10pct"], ep_dentro=d["ep"], entre=e["efeito_10pct"], ep_entre=e["ep"], p_diferenca=2 * norm.sf(abs(e["efeito_10pct"] - d["efeito_10pct"]) / np.hypot(e["ep"], d["ep"]))))
    return pd.DataFrame(L)


def _com_atrasos(f, n=2):
    k = D.ler("coeficientes_2008_2025"); k = k[k.coef_regra < 3.8].assign(z=R.dente(k["pop"][k.coef_regra < 3.8]), t=np.log(k.coef_implicito), lp=np.log(k["pop"]))[["cod_ibge", "ano", "z", "t", "lp"]]
    for j in range(1, n + 1): f = f.merge(k.assign(ano=k.ano + j).rename(columns={c: f"{c}_{j}" for c in ("z", "t", "lp")}), on=["cod_ibge", "ano"], how="left")
    return f


def defasagens(f):
    """FPM do ano e dos dois anteriores juntos, cada um com o seu instrumento; a soma é a resposta em três anos."""
    f = _com_atrasos(f); L = []
    for y in ("l_rec", "l_desp", "l_admleg", "l_pessoal", "l_invest"):
        for n, u, td in (("nível", "cod_ibge", False), ("reta própria", "cod_ibge", True), ("dentro dos períodos", "mun_periodo", False)):
            q = f[np.isfinite(f[[y, "z", "z_1", "z_2", "t", "t_1", "t_2"]].astype(float)).all(axis=1)]; q = q[q.groupby(u)[y].transform("size") > (2 if td else 1)]; M = projetar(np.column_stack([q[y], q.t, q.t_1, q.t_2, q.z, q.z_1, q.z_2, R.spline(q.lp, 6), R.spline(q.lp_1, 6), R.spline(q.lp_2, 6)]), q[u], q.g, q.ano if td else None)
            b, V = R.mqo_grupo(M[:, 0], np.column_stack([M[:, 1:4], M[:, 7:]]), q.cod_ibge.values, None, M[:, 4:]); s = 100 * U * V[:3, :3].sum() ** .5; e = 100 * U * b[:3]; L.append(dict(variavel=y, nome=nomes(y), modelo=n, ano=e[0], um_ano_antes=e[1], dois_anos_antes=e[2], soma=e.sum(), ep_soma=s, ic_inf=e.sum() - 1.96 * s, ic_sup=e.sum() + 1.96 * s, n=len(q), municipios=q.cod_ibge.nunique()))
    return pd.DataFrame(L)


def antecipacao(f):
    """O degrau de hoje não pode mudar as contas de ontem. Sem e com o degrau anterior, sem e com reta própria."""
    v = ["l_rec", "l_desp"]; q = f.merge(f[["cod_ibge", "ano", "z", "lp"] + v].assign(ano=f.ano + 1).rename(columns={c: c + "_ant" for c in ["z", "lp"] + v}), on=["cod_ibge", "ano"])
    return pd.DataFrame([dict(variavel=y, nome=nomes(y) + " do ano anterior", reta_propria=td, com_degrau_anterior=bool(c), **estimar(q, y + "_ant", tendencia=td, ctrl=c)) for y in v for td in (False, True) for c in ((), ("z_ant", "lp_ant"))])


def mundos(f):
    """O que cada especificação devolveria se o efeito verdadeiro fosse conhecido e sem ruído, com as trajetórias reais do coeficiente. Efeito de longo prazo: 0,2% por 1% de FPM."""
    f = _com_atrasos(f, 3); L = []
    for n, w in (("todo no mesmo ano", [1]), ("metade no ano, metade no seguinte", [.5, .5]), ("um quarto por ano, em quatro anos", [.25] * 4)):
        q = f.assign(y=.2 * sum(p * f["t" if j == 0 else f"t_{j}"] for j, p in enumerate(w))); L.append(dict(resposta=n, longo_prazo=20 * U, nivel=estimar(q, "y")["efeito_10pct"], reta_propria=estimar(q, "y", tendencia=True)["efeito_10pct"], dentro_dos_periodos=estimar(q, "y", unid="mun_periodo")["efeito_10pct"]))
    return pd.DataFrame(L)


def equivalencia():
    """Intervalos dos resultados sociais lidos de três modos: o efeito, o menor efeito que seria visto e a menor margem em que se poderia afirmar 'igual'. Nenhuma margem foi fixada antes: a coluna é descrição, não teste."""
    s = D.ler("serra_efeitos"); s = s[s.principal & ((s.bloco == "social") | s.variavel.str.startswith("pct_"))]; e = D.ler("serra_efeito_fixo"); e = e[e.variavel.str.startswith("pct_")]; s = pd.concat([s[s.bloco == "social"].assign(comparacao="dentes de serra"), e.assign(comparacao="mesma cidade")])
    return s.assign(menor_efeito_detectavel=2.8 * s.ep, menor_margem_de_equivalencia=s.efeito_10pct.abs() + 1.645 * s.ep, margem_em_desvios=(s.efeito_10pct.abs() + 1.645 * s.ep) / s.dp)[["comparacao", "variavel", "nome", "efeito_10pct", "ep", "ic_inf", "ic_sup", "dp", "menor_efeito_detectavel", "menor_margem_de_equivalencia", "margem_em_desvios"]]


def familias_de_testes():
    """Correção de Holm por método e com os três métodos fiscais juntos."""
    rd, sr, fe = D.ler("rdd_efeitos"), D.ler("serra_efeitos"), D.ler("serra_efeito_fixo"); lf = D.ler("limites_falsos_rdd"); F = {"salto (previsto)": rd[(rd.bloco == "fiscal") & (rd.variavel != "l_fpm")], "dentes de serra (acrescentado)": sr[sr.principal & (sr.bloco == "fiscal")], "mesma cidade (acrescentado)": fe[fe.bloco == "fiscal"]}
    J = pd.concat([v.assign(metodo=k) for k, v in F.items()]); F["os três juntos"] = J; F["resultados sociais, dentes de serra"] = sr[sr.principal & (sr.bloco == "social")]; F["limites falsos, com o próprio FPM"] = lf; L = []
    for k, v in F.items(): h = R.holm(v.p_valor) < .05; q = v[h]; L.append(dict(familia=k, testes=len(v), p_abaixo_de_005=int((v.p_valor < .05).sum()), resistem_a_holm=int(h.sum()), quais="; ".join((q.metodo.str.split(" \\(").str[0] + ": " + q.variavel) if "metodo" in q else q.variavel)))
    return pd.DataFrame(L)


def rodar():
    from . import tcu
    m, s = tcu.comparar(D.ler("coeficientes_2008_2025")); D.salvar(m, "coeficientes_tcu"); D.salvar(s, "coeficientes_tcu_resumo"); f = base()
    for n, g in (("despesa_familia", familia), ("despesa_entre_periodos", entre_periodos), ("despesa_defasagens", defasagens), ("despesa_antecipacao", antecipacao), ("despesa_mundos_simulados", mundos)): D.salvar(g(f), n)
    D.salvar(equivalencia(), "equivalencia"); D.salvar(familias_de_testes(), "familias_de_testes")
