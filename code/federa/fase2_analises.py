"""Perguntas 1 a 7 da Fase II. Tudo aqui é descritivo: nenhuma estimativa é causal."""
from __future__ import annotations
import numpy as np
import pandas as pd
import statsmodels.api as sm
from . import fpm


def gini(x, w):
    o = np.argsort(x); x, w = np.asarray(x, float)[o], np.asarray(w, float)[o]
    W = np.cumsum(w) / w.sum(); L = np.cumsum(x * w) / (x * w).sum()
    W, L = np.r_[0, W], np.r_[0, L]
    return 1 - np.sum((W[1:] - W[:-1]) * (L[1:] + L[:-1]))


def quantil(x, w, q):
    o = np.argsort(x); x, w = np.asarray(x, float)[o], np.asarray(w, float)[o]
    return float(np.interp(q, (np.cumsum(w) - w / 2) / w.sum(), x))


def theil(x, w, grupo):
    """Theil-T do FPM por habitante, ponderado pela população, dividido em entre e dentro dos grupos."""
    d = pd.DataFrame({"x": np.asarray(x, float), "w": np.asarray(w, float), "g": np.asarray(grupo, dtype=object)}).dropna()
    d = d[d.x > 0]; mu = np.average(d.x, weights=d.w); W = d.w.sum()
    t = (d.w / W * d.x / mu * np.log(d.x / mu)).sum()
    gm = d.assign(t=d.x * d.w).groupby("g")[["t", "w"]].sum(); m = gm.t / gm.w
    e = (gm.w / W * m / mu * np.log(m / mu)).sum()
    return t, e


# ------------------------------------------------------------------ 1
def q1(p, c):
    linhas = []
    for a in [2019, 2020, 2021, 2022, 2024, 2025]:
        d = p[(p.ano == a)].dropna(subset=["fpm_pc"]).merge(c[["cod_ibge", "uf"]], on="cod_ibge")
        x, w = d.fpm_pc.values, d.populacao.values
        fx = fpm.faixa_nome(d.populacao).astype(str)
        t, e = theil(x, w, fx); _, eu = theil(x, w, d.uf)
        linhas.append(dict(ano=a, municipios=len(d), total_bi=d.fpm_r.sum() / 1e9, media_nacional=d.fpm_r.sum() / w.sum(),
                           mediana_municipios=np.median(x), p10_municipios=np.quantile(x, .1), p90_municipios=np.quantile(x, .9),
                           p10_hab=quantil(x, w, .1), mediana_hab=quantil(x, w, .5), p90_hab=quantil(x, w, .9),
                           gini_hab=gini(x, w), theil=t, theil_entre_faixas_pct=100 * e / t, theil_entre_estados_pct=100 * eu / t))
    anual = pd.DataFrame(linhas)
    g = c.dropna(subset=["fpm_pc_m"]).groupby("faixa", observed=True)
    faixa = pd.concat([g.size().rename("municipios"), g.pop2025.sum().rename("populacao"),
                       g.fpm_pc_m.quantile([.1, .5, .9]).unstack().set_axis(["fpm_pc_p10", "fpm_pc_mediana", "fpm_pc_p90"], axis=1),
                       g.rec_corrente_bruta_pc_m.median().rename("receita_corrente_pc_mediana"),
                       g.rec_corrente_bruta_pc_m.quantile(.1).rename("receita_corrente_pc_p10"),
                       g.rec_corrente_bruta_pc_m.quantile(.9).rename("receita_corrente_pc_p90"),
                       g.share_renda_pc_ate_1_2_sm_2022.median().rename("pobreza_mediana"),
                       g.renda_dom_pc_media_2022.median().rename("renda_dom_pc_mediana")], axis=1).reset_index()
    return anual, faixa


def ols(y, X, cluster):
    r = sm.OLS(y, X.astype(float)).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(cluster)[0]})
    return r


def _X(d, cols, fe=None):
    X = d[cols].copy(); X.insert(0, "const", 1.0)
    if fe is not None:
        X = pd.concat([X, pd.get_dummies(d[fe], drop_first=True, dtype=float)], axis=1)
    return X


def tab(r, nomes, modelo, n):
    ic = r.conf_int()
    return pd.DataFrame([dict(modelo=modelo, variavel=v, coef=r.params[v], ep=r.bse[v], ic_inf=ic.loc[v, 0], ic_sup=ic.loc[v, 1],
                              p_valor=r.pvalues[v], n=n, r2=r.rsquared) for v in nomes])


def preparar(c):
    d = c.copy()
    d["lpop"] = np.log(d.pop2025); d["lrenda"] = np.log(d.renda_dom_pc_media_2022); d["ldens"] = np.log(d.densidade_hab_km2)
    d["urb"] = d.taxa_urbanizacao_2022; d["pobreza"] = d.share_renda_pc_ate_1_2_sm_2022; d["idosos"] = d.pop_65mais_share_2022
    d["lpib"] = np.log(d.pib_pc_m); d["pequeno"] = (d.pop2025 <= 10188).astype(float)
    d["lprop"] = np.log(d.rec_tributaria_propria_pc_m.where(d.rec_tributaria_propria_pc_m > 0))
    return d


# ------------------------------------------------------------------ 2
def q2(c):
    d = preparar(c); out = []
    a = d.dropna(subset=["lprop", "lpib", "lrenda", "urb", "ldens"])
    out.append(tab(ols(a.lprop, _X(a, ["lpop"]), a.uf), ["lpop"], "A: só população", len(a)))
    out.append(tab(ols(a.lprop, _X(a, ["lpop"], "uf"), a.uf), ["lpop"], "B: população + Estado", len(a)))
    v = ["lpop", "lpib", "lrenda", "urb", "ldens"]
    r = ols(a.lprop, _X(a, v, "uf"), a.uf); out.append(tab(r, v, "C: população + PIB, renda, urbanização, densidade, Estado", len(a)))
    for nome, s in (("C, até 10.188 hab.", a.pop2025 <= 10188), ("C, 10.189 a 101.880", a.pop2025.between(10189, 101880)), ("C, acima de 101.880", a.pop2025 > 101880)):
        x = a[s]; out.append(tab(ols(x.lprop, _X(x, v, "uf"), x.uf), v, nome, len(x)))
    # quanto da diferença entre faixas resta depois dos controles
    aj = a.assign(residuo=r.resid)
    comp = aj.groupby("faixa", observed=True).agg(n=("lprop", "size"), propria_pc_mediana=("rec_tributaria_propria_pc_m", "median"),
                                                  pib_pc_mediano=("pib_pc_m", "median"), propria_sobre_pib=("esforco_pib", "median"),
                                                  transf_estados_pc=("rec_transf_estados_pc_m", "median")).reset_index()
    a2 = pd.concat([a, ], axis=0)
    X = _X(a2, v[1:], "uf"); r2 = ols(a2.lprop, X, a2.uf)
    comp["desvio_do_previsto_sem_populacao_pct"] = [100 * (np.exp(np.median(r2.resid[a2.faixa == f])) - 1) for f in comp.faixa]
    return pd.concat(out, ignore_index=True), comp


# ------------------------------------------------------------------ 3
def q3(k, c):
    pop25 = c.set_index("cod_ibge").pop2025
    d = k[k["pop"].notna()].copy()
    d["cota_pc"] = d.credito / d["pop"]
    linhas, contagem = [], []
    for ano, x in d.groupby("ano"):
        for i, L in enumerate(fpm.LIMIARES):
            lo, hi = fpm.FAIXAS[i][1], fpm.FAIXAS[i + 1][1]
            h = .05 * L
            ab, ac = x[(x["pop"] > L - h) & (x["pop"] <= L)], x[(x["pop"] > L) & (x["pop"] <= L + h)]
            linhas.append(dict(ano=ano, limiar=L, coef_abaixo=lo, coef_acima=hi, salto_regra_pct=100 * (hi / lo - 1),
                               n_abaixo=len(ab), n_acima=len(ac), coef_medio_abaixo=ab.coef_implicito.mean(), coef_medio_acima=ac.coef_implicito.mean(),
                               abaixo_igual_regra_pct=100 * (ab.situacao == "igual à regra").mean(),
                               salto_medio_pago_pct=100 * (ac.coef_implicito.mean() / ab.coef_implicito.mean() - 1) if len(ab) and len(ac) else np.nan,
                               fpm_pc_abaixo=ab.cota_pc.mean(), fpm_pc_acima=ac.cota_pc.mean(),
                               valor_02_mediana_uf=.2 * x.groupby("uf").cota_unitaria_uf.first().median()))
            contagem.append(dict(ano=ano, limiar=L, n_2pct_abaixo=int(((x["pop"] >= (L + .5) * .98) & (x["pop"] <= L)).sum()),
                                 n_2pct_acima=int(((x["pop"] > L) & (x["pop"] <= (L + .5) * 1.02)).sum())))
    t = pd.DataFrame(linhas); n = pd.DataFrame(contagem)
    # salto conjunto (limiares de coeficiente < 3,8): regressão linear local em log, inclinações por lado, cota estadual já retirada
    pool = []
    for ano, x in d.groupby("ano"):
        for h in (.05, .10):
            z = []
            for i, L in enumerate(fpm.LIMIARES[:15]):
                q = x[(x["pop"] / L - 1).abs() <= h].copy(); q["dist"] = q["pop"] / L - 1 - (.5 / L); q["L"] = L
                q["salto_teorico"] = np.log(fpm.FAIXAS[i + 1][1] / fpm.FAIXAS[i][1]); z.append(q)
            z = pd.concat(z); z["acima"] = (z.dist > 0).astype(float); z["dir"] = z.dist * z.acima; z["esq"] = z.dist * (1 - z.acima)
            r = ols(np.log(z.coef_implicito), pd.concat([_X(z, ["acima", "dir", "esq"]), pd.get_dummies(z.L, drop_first=True, dtype=float).set_axis([f"L{j}" for j in range(z.L.nunique() - 1)], axis=1)], axis=1), z.cod_ibge)
            ic = r.conf_int().loc["acima"]
            pool.append(dict(ano=ano, janela_pct=100 * h, n=len(z), salto_pago_log=r.params["acima"], ic_inf=ic[0], ic_sup=ic[1], salto_regra_log=z.salto_teorico.mean()))
    # cota estadual: o mesmo coeficiente vale montantes diferentes
    uf = d[d.ano == 2025].groupby("uf").agg(cota_unitaria=("cota_unitaria_uf", "first"), municipios=("cod_ibge", "size")).reset_index().sort_values("cota_unitaria")
    uf["valor_coef_0_6"] = .6 * uf.cota_unitaria; uf["valor_do_degrau_0_2"] = .2 * uf.cota_unitaria; uf["razao_sobre_mediana"] = uf.cota_unitaria / uf.cota_unitaria.median()
    prot = d[d.situacao.str.startswith("acima")].assign(extra=lambda z: (z.coef_implicito - z.coef_regra) * z.cota_unitaria_uf)
    prot = prot.groupby("ano").agg(municipios=("cod_ibge", "size"), valor_acima_da_regra_mi=("extra", lambda s: s.sum() / 1e6)).reset_index()
    sit = d.groupby(["ano", "situacao"]).size().unstack(fill_value=0).reset_index()
    return t, pd.DataFrame(pool), n, uf, prot, sit


# ------------------------------------------------------------------ 4
def uniao_e_estado(p):
    """Mediana municipal da parte da receita corrente que vem direto da União e do Estado (contas 1.7.1 e 1.7.2), sem Fundeb e outros repasses (correção C01, achado A01)."""
    d = p.rec_transf_uniao_r + p.rec_transf_estados_r; ok = d.notna() & p.rec_corrente_bruta_r.notna(); g = pd.DataFrame(dict(c=p.cod_ibge, d=d, r=p.rec_corrente_bruta_r))[ok].groupby("c").sum(); r = g.d / g.r
    return pd.DataFrame([dict(mediana=r.median(), p25=r.quantile(.25), p75=r.quantile(.75), municipios=len(r))])


def q4(p, c):
    g = c.groupby("faixa", observed=True)
    f = lambda col, cond: g[col].apply(lambda s: 100 * cond(s.dropna()).mean())
    t = pd.concat([g.dep_fpm.count().rename("municipios_com_dado"), g.dep_fpm.median().rename("fpm_sobre_receita"), g.dep_transf.median().rename("transferencias_sobre_receita"),
                   g.part_propria.median().rename("propria_sobre_receita"), f("dep_fpm", lambda s: s > .5).rename("pct_municipios_fpm_acima_50"),
                   f("dep_transf", lambda s: s > .9).rename("pct_municipios_transf_acima_90"), f("part_propria", lambda s: s < .1).rename("pct_municipios_propria_abaixo_10")], axis=1).reset_index()
    br = dict(faixa="Brasil", municipios_com_dado=c.dep_fpm.count(), fpm_sobre_receita=c.dep_fpm.median(), transferencias_sobre_receita=c.dep_transf.median(), propria_sobre_receita=c.part_propria.median(),
              pct_municipios_fpm_acima_50=100 * (c.dep_fpm.dropna() > .5).mean(), pct_municipios_transf_acima_90=100 * (c.dep_transf.dropna() > .9).mean(), pct_municipios_propria_abaixo_10=100 * (c.part_propria.dropna() < .1).mean())
    t["faixa"] = t.faixa.astype(str); t = pd.concat([t, pd.DataFrame([br])], ignore_index=True)
    ag = p.dropna(subset=["rec_corrente_bruta", "rec_transf_correntes", "rec_tributaria_propria", "fpm_bruto"]).groupby("ano")[["rec_corrente_bruta", "rec_transf_correntes", "rec_tributaria_propria", "fpm_bruto"]].agg("sum")
    ag = ag.div(ag.rec_corrente_bruta, axis=0).drop(columns="rec_corrente_bruta").reset_index()
    return t, ag, c[["cod_ibge", "municipio", "uf", "faixa", "n_anos_dca", "dep_fpm", "dep_transf", "part_propria", "propria_sobre_despesa", "propria_sobre_admleg"]]


# ------------------------------------------------------------------ 5
def q5(p, c):
    d = p[p.ano == 2025].copy(); d["faixa"] = fpm.faixa_nome(d.populacao).astype(str)
    fis = d.dropna(subset=["rec_corrente_bruta", "rec_tributaria_propria", "desp_total_exceto_intra_liq", "admleg"])
    g = lambda x, v: 100 * x.groupby("faixa")[v].sum() / x[v].sum()
    t = pd.DataFrame({"municipios_pct": 100 * d.groupby("faixa").size() / len(d), "populacao_pct": g(d, "populacao"), "fpm_pct": g(d.dropna(subset=["fpm"]), "fpm"),
                      "populacao_pct_com_dca": g(fis, "populacao"), "receita_corrente_pct": g(fis, "rec_corrente_bruta"), "receita_propria_pct": g(fis, "rec_tributaria_propria"),
                      "despesa_total_pct": g(fis, "desp_total_exceto_intra_liq"), "administracao_legislativo_pct": g(fis, "admleg")})
    t["fpm_sobre_populacao"] = t.fpm_pct / t.populacao_pct; t["receita_sobre_populacao"] = t.receita_corrente_pct / t.populacao_pct_com_dca
    ordem = list(fpm.faixa_nome(pd.Series([1.])).cat.categories)
    return t.loc[[o for o in ordem if o in t.index]].reset_index(names="faixa"), len(fis)


# ------------------------------------------------------------------ 6
def q6(c, reps=200, semente=20261228):
    d = preparar(c); d = d.assign(cam=d.admleg_r_m, lcam=np.log(d.admleg_r_m), lfpm=np.log(d.fpm_r_m), lrec=np.log(d.rec_corrente_bruta_r_m))
    d["resto"] = np.log((d.desp_total_exceto_intra_liq_r_m - d.admleg_r_m).where(lambda s: s > 0))
    d["lsaude"], d["leduc"] = np.log(d.desp_f10_saude_liq_r_m), np.log(d.desp_f12_educacao_liq_r_m)
    d["ladm"], d["lleg"] = np.log(d.desp_f04_administracao_liq_r_m), np.log(d.desp_f01_legislativa_liq_r_m)
    ctr = ["lpop", "lrenda", "urb", "ldens", "idosos"]; out = []
    for y, nome in (("lcam", "Administração + Legislativo"), ("ladm", "Administração"), ("lleg", "Legislativo"), ("lsaude", "Saúde"), ("leduc", "Educação"), ("resto", "Demais despesas (sem administração e Legislativo)")):
        a = d.replace([np.inf, -np.inf], np.nan).dropna(subset=[y] + ctr)
        out.append(tab(ols(a[y], _X(a, ctr, "uf"), a.uf), ["lpop"], nome, len(a)))
        s = a[a.pop2025 <= 30564]; out.append(tab(ols(s[y], _X(s, ctr, "uf"), s.uf), ["lpop"], nome + ", até 30.564 hab.", len(s)))
    a = d.replace([np.inf, -np.inf], np.nan).dropna(subset=["lcam", "lrec"] + ctr); s = a[a.pop2025 <= 30564]
    out.append(tab(ols(s.lcam, _X(s, ctr + ["lrec"], "uf"), s.uf), ["lpop", "lrec"], "Administração + Legislativo, com receita corrente, até 30.564 hab.", len(s)))
    el = pd.concat(out, ignore_index=True)
    # parte fixa: custo = F + v.população, municípios até 20 mil hab. (mediana e 10% de menor custo), bootstrap por município
    z = d[(d.pop2025 <= 20000) & d.cam.notna() & (d.cam > 0)]; rng = np.random.default_rng(semente); lin = []
    def aj(x, q):
        X = np.c_[np.ones(len(x)), x.pop2025.values / 1000]; return sm.QuantReg(x.cam.values / 1e6, X).fit(q=q, max_iter=2000).params
    for q in (.1, .5):
        f = aj(z, q); bs = np.array([aj(z.iloc[rng.integers(0, len(z), len(z))], q) for _ in range(reps)])
        i = np.percentile(bs, [2.5, 97.5], axis=0)
        lin.append(dict(quantil=q, n=len(z), fixo_mi=f[0], fixo_ic_inf=i[0, 0], fixo_ic_sup=i[1, 0], por_mil_hab_mi=f[1], por_mil_ic_inf=i[0, 1], por_mil_ic_sup=i[1, 1],
                        parte_fixa_pct_2_5mil=100 * f[0] / (f[0] + 2.5 * f[1]), parte_fixa_pct_5mil=100 * f[0] / (f[0] + 5 * f[1]), parte_fixa_pct_10mil=100 * f[0] / (f[0] + 10 * f[1]), parte_fixa_pct_20mil=100 * f[0] / (f[0] + 20 * f[1])))
    g = d.groupby("faixa", observed=True)
    fx = pd.concat([g.cam.count().rename("n"), g.cam.median().rename("admleg_total_mediano"), g.admleg_pc_m.quantile([.1, .5, .9]).unstack().set_axis(["admleg_pc_p10", "admleg_pc_mediana", "admleg_pc_p90"], axis=1),
                    g.desp_f04_administracao_liq_pc_m.median().rename("administracao_pc"), g.desp_f01_legislativa_liq_pc_m.median().rename("legislativo_pc"), g.admleg_sobre_despesa.median().rename("admleg_sobre_despesa"),
                    g.desp_f10_saude_liq_pc_m.median().rename("saude_pc"), g.desp_f12_educacao_liq_pc_m.median().rename("educacao_pc")], axis=1).reset_index()
    return el, pd.DataFrame(lin), fx


# ------------------------------------------------------------------ 7
def _demean2(d, cols, a, b, it=200, tol=1e-9):
    x = d[cols].astype(float).copy()
    for _ in range(it):
        y = x - x.groupby(d[a]).transform("mean"); y = y - y.groupby(d[b]).transform("mean")
        if (y - x).abs().values.max() < tol:
            break
        x = y
    return x


def q7(p, c):
    g = c.groupby("faixa", observed=True)
    fx = pd.concat([g.propria_sobre_despesa.count().rename("n"), g.propria_sobre_despesa.median().rename("propria_sobre_despesa"), g.propria_sobre_admleg.median().rename("propria_sobre_admleg"),
                    g.propria_sobre_admleg.apply(lambda s: 100 * (s.dropna() < 1).mean()).rename("pct_nao_cobre_admleg")], axis=1).reset_index()
    fx["faixa"] = fx.faixa.astype(str)
    s = c.propria_sobre_admleg.dropna(); ok = c.dropna(subset=["propria_sobre_admleg"])
    tot = dict(n=len(s), nao_cobrem=int((s < 1).sum()), pct=100 * (s < 1).mean(), pop_nao_cobrem_pct=100 * ok[ok.propria_sobre_admleg < 1].pop2025.sum() / ok.pop2025.sum())
    d = p[(p.rec_tributaria_propria > 0) & (p.rec_transf_correntes > 0) & (p.desp_total_exceto_intra_liq > 0)].copy()
    d["y"], d["prop"], d["transf"] = np.log(d.desp_total_exceto_intra_liq_r), np.log(d.rec_tributaria_propria_r), np.log(d.rec_transf_correntes_r)
    d["yadm"] = np.log(d.admleg_r.where(d.admleg_r > 0)); d["yinv"] = np.log(d.desp_investimentos_liq_r.where(d.desp_investimentos_liq_r > 0))
    d = d.merge(c[["cod_ibge", "pop2025"]], on="cod_ibge"); out = []
    for y, nome in (("y", "Despesa total"), ("yadm", "Administração + Legislativo"), ("yinv", "Investimentos")):
        for gr, sel in (("todos", slice(None)), ("até 10.188 hab.", d.pop2025 <= 10188), ("acima de 101.880 hab.", d.pop2025 > 101880)):
            x = d.loc[sel].dropna(subset=[y]); x = x[x.groupby("cod_ibge").ano.transform("size") > 1]
            q = _demean2(x, [y, "prop", "transf"], "cod_ibge", "ano")
            r = sm.OLS(q[y], q[["prop", "transf"]]).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(x.cod_ibge)[0]})
            out.append(tab(r, ["prop", "transf"], f"{nome}, {gr} (efeitos fixos de município e ano)", len(x)))
    return fx, tot, pd.concat(out, ignore_index=True)


# ------------------------------------------------------------------ 3b
def concentracao_nos_limites(series: dict):
    """Conta municípios logo abaixo e logo acima dos limites legais e de limites falsos (placebo).

    Sem concentração, os dois lados têm contagens parecidas. O teste binomial é descritivo: não aponta causa."""
    from scipy.stats import binomtest
    L0 = np.array(fpm.LIMIARES[:15]) + .5; out = []             # mesma definição da Fase VI: 15 primeiros limites, no meio entre o último habitante da faixa e o seguinte (correção C16, achado A08)
    for nome, x in series.items():
        x = np.asarray(x, float); x = x[~np.isnan(x)]
        for tipo, f in (("limites legais", 1.0), ("placebo x0,90", .9), ("placebo x0,95", .95), ("placebo x1,05", 1.05), ("placebo x1,10", 1.1)):
            for h in (.01, .02):
                L = L0 * f; a = int(sum(((x >= l * (1 - h)) & (x <= l)).sum() for l in L)); b = int(sum(((x > l) & (x <= l * (1 + h))).sum() for l in L))
                out.append(dict(populacao=nome, limites=tipo, janela_pct=100 * h, abaixo=a, acima=b, razao=b / a, p_binomial=binomtest(b, a + b).pvalue))
    return pd.DataFrame(out)
