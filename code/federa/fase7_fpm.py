"""Simulações 1 a 3 da Fase VII: outras regras para repartir o FPM, com o total nacional fixo.

Contas de primeira rodada mais o efeito no Fundeb. Não preveem reação de prefeituras nem efeito social."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import fpm, config, fase7_dados as D
from .fase2_analises import gini, quantil
from .fase2_cenarios import regra_tcu, proporcional

COMP = {"populacao": "População", "pobreza": "Pobreza (até meio salário mínimo por pessoa)", "criancas": "Crianças de 0 a 14 anos", "idosos": "Pessoas de 65 anos ou mais", "saneamento": "Falta de água, esgoto e coleta de lixo", "analfabetismo": "Analfabetismo, 15 anos ou mais"}
PESOS = np.array([1 / 3, 1 / 3, 1 / 12, 1 / 12, 1 / 12, 1 / 12])                  # central: um terço população, um terço pobreza, um terço as quatro outras
SEMENTE = 20261229
NOMES = {"A_atual": "FPM de 2025, como foi pago", "P1_por_habitante": "1. Valor igual por habitante", "P1b_mantem_capitais": "1b. Igual por habitante, com os 10% das capitais", "P1c_no_estado": "1c. Igual por habitante dentro de cada Estado",
         "P2_necessidades": "2. População, pobreza e necessidades", "P2b_com_escala": "2b. Necessidades com custo de escala inteiro", "P2c_meia_escala": "2c. Necessidades com metade do custo de escala", "P2d_menos_capacidade": "2d. Necessidades menos receita própria e do Estado",
         "P3_faixas_novas": "3a. Regra atual com faixas menores abaixo de 10.188", "P3_teto4": "3b. Teto de 4 vezes a média por habitante", "P3_teto2": "3c. Teto de 2 vezes a média por habitante", "P3_metade": "3d. Metade do caminho até o cenário 2c"}


def curva_custo():
    """Custo por habitante para os mesmos resultados, por porte (Fase III, 20 a 50 mil = 1), na população mediana de cada faixa."""
    t = D.ler("custo_escala", "fase3"); t = t[t.comparacao == "mesmos resultados, ambiente e Estado"].set_index("faixa").mqo_pct; b = D.ler("base_analise_fase3", "fase3"); b = b[b.na_amostra].pop2025.astype(float); c = [0, 5000, 10188, 20000, 50000, 1e5, 5e5, np.inf]
    return np.array([np.log(b[(b > i) & (b <= j)].median()) for i, j in zip(c[:-1], c[1:])]), np.log1p(t.values / 100)


_CURVA = None


def escala(pop, e=1.):
    """Fator de custo por habitante. e = 0 ignora o custo extra das pequenas, 1 aceita todo o que a Fase III mediu. Abaixo da mediana da menor faixa, segue a mesma inclinação."""
    global _CURVA
    if _CURVA is None: _CURVA = curva_custo()
    x, y = _CURVA; l = np.log(np.asarray(pop, float)); v = np.interp(l, x, y); return np.exp(e * np.where(l < x[0], y[0] + (l - x[0]) * (y[1] - y[0]) / (x[1] - x[0]), v))


def partes(d, e=0.) -> np.ndarray:
    """Matriz município x componente; cada coluna soma 1. Linha com dado ausente fica NaN."""
    X = np.column_stack([np.ones(len(d)), d.pobreza22, d.jovens22, d.idosos22, d.sem_saneamento, d.analfabetismo]) * d.pop2025.values[:, None] * escala(d.pop2025, e)[:, None]
    X[np.isnan(X).any(axis=1)] = np.nan; return X / np.nansum(X, axis=0)


def repartir(d, peso):
    return proporcional(d, pd.Series(peso, index=d.index), d.fpm_atual.sum())


def menos_capacidade(d, peso):
    """Piso G por unidade de necessidade: FPM = max(0, G x necessidade - capacidade), com soma igual ao fundo."""
    w = pd.Series(peso, index=d.index); sem = w.isna() | d.capacidade.isna() | (d.capacidade <= 0); o = d.fpm_atual.where(sem); R = d.fpm_atual[~sem].sum(); w, c = w[~sem], d.capacidade[~sem]; lo, hi = 0., 1e14
    for _ in range(200):
        G = (lo + hi) / 2; lo, hi = (G, hi) if np.maximum(0, G * w - c).sum() < R else (lo, G)
    v = np.maximum(0, G * w - c); o[~sem] = v * R / v.sum(); return o


def teto(d, k):
    """Ninguém passa de k vezes a média nacional por habitante; a sobra vai, por habitante, a quem está abaixo do teto."""
    T, P = d.fpm_atual.sum(), d.pop2025.sum(); lim = k * T / P * d.pop2025; x = d.fpm_atual.astype(float).copy(); preso = pd.Series(False, index=d.index)
    for _ in range(100):
        preso |= x >= lim - 1e-6; x = x.where(~preso, lim); falta = T - x.sum()
        if abs(falta) < 1e-3: break
        x[~preso] += falta * d.pop2025[~preso] / d.pop2025[~preso].sum()
    return x


def coef_faixas_novas(pop):
    """Regra atual com dois degraus novos: 0,2 até 3.396 e 0,4 até 6.792 habitantes (mesma largura dos degraus seguintes)."""
    p = np.asarray(pop, float); return np.where(p <= 3396, .2, np.where(p <= 6792, .4, fpm.coeficiente(p)))


def pib_estados(d):
    p = pd.read_parquet(config.PROCESSED / "painel_municipal_anual.parquet", columns=["cod_ibge", "ano", "pib"]); p = p[p.ano == 2022]; p["cod_ibge"] = p.cod_ibge.astype(int); z = p.merge(d[["cod_ibge", "uf", "pop_censo2022"]], on="cod_ibge"); g = z.groupby("uf")[["pib", "pop_censo2022"]].sum(); return g.pib / g.pop_censo2022, z.pib.sum() / z.pop_censo2022.sum()


def cenarios(d):
    T = d.fpm_atual.sum(); s = pd.DataFrame({"A_atual": d.fpm_atual}, index=d.index); pop = d.pop2025.astype(float); u, b = pib_estados(d)
    s["P1_por_habitante"] = repartir(d, pop); s["P1b_mantem_capitais"] = proporcional(d, pop, T, manter_capitais=True); s["P1c_no_estado"] = d.fpm_atual.groupby(d.uf).transform("sum") * pop / pop.groupby(d.uf).transform("sum")
    s["P2_necessidades"], s["P2b_com_escala"], s["P2c_meia_escala"] = (repartir(d, partes(d, e) @ PESOS) for e in (0, 1, .5)); s["P2d_menos_capacidade"] = menos_capacidade(d, partes(d) @ PESOS)
    # as faixas novas entram como mudança sobre a regra pura, para não confundir com o fim das proteções
    r0, r1 = regra_tcu(d, T, u, b), regra_tcu(d, T, u, b, coef=coef_faixas_novas); x = d.fpm_atual * r1 / r0; s["P3_faixas_novas"] = x * T / x.sum()
    s["P3_teto4"], s["P3_teto2"] = teto(d, 4), teto(d, 2); s["P3_metade"] = .5 * d.fpm_atual + .5 * s.P2c_meia_escala
    assert (s.sum() - T).abs().max() < 1, "um cenário não preserva o total nacional"
    return s


def efeito_fundeb(d, dif: pd.DataFrame, fe: pd.Series):
    """Segunda rodada: o Fundeb retém parte do FPM e devolve por matrícula dentro do Estado. Parte volta à rede estadual.

    retenção = deduções nacionais / FPM creditado, igual para todos; quem recebe = parcela atual do Fundeb no Estado (matrículas fixas)."""
    ok = d.fpm_deducao_fundeb.between(.05 * d.fpm_atual, .5 * d.fpm_atual); r = d.fpm_deducao_fundeb[ok].sum() / d.fpm_atual[ok].sum(); f = d.fundeb.fillna(0.); tot = f.groupby(d.uf).sum() + fe.reindex(sorted(d.uf.unique())).fillna(0.); tot["DF"] = fe["DF"]
    f = f.where(d.uf != "DF", fe["DF"]); cota = f / d.uf.map(tot); caixa = r * dif.groupby(d.uf).sum(); o = pd.DataFrame({c: cota * d.uf.map(caixa[c]) for c in dif}, index=d.index); return o, r, caixa


def grupos_pobreza(d):
    q = d.pobreza22.notna(); L = [quantil(d.pobreza22[q], d.pop2025[q].astype(float), z) for z in (.2, .4, .6, .8)]; return pd.Series(np.where(q, 1 + np.searchsorted(L, d.pobreza22.fillna(0), side="right"), 0), index=d.index)


def resumo(d, v, nome, q5, extra=None):
    dif = v - d.fpm_atual; pop = d.pop2025.astype(float); R = d.rec_corrente_bruta_r; rel = dif / R; T = d.fpm_atual.sum(); pc = v / pop; g, l = dif > 1, dif < -1; peq = d.pop2025 <= 5000; tot = (R + dif) / pop; ok = tot.notna()
    r = dict(cenario=nome, total_bi=v.sum() / 1e9, ganham=int(g.sum()), perdem=int(l.sum()), pop_perde_mi=pop[l].sum() / 1e6, muda_de_maos_bi=dif[g].sum() / 1e9, muda_de_maos_pct=100 * dif[g].sum() / T, perdem_mais_10pct_receita=int((rel < -.1).sum()), perdem_mais_20pct_receita=int((rel < -.2).sum()),
             fpm_hab_ate5mil=v[peq].sum() / pop[peq].sum(), var_ate5mil_pct=100 * (v[peq].sum() / d.fpm_atual[peq].sum() - 1), parte_ate5mil_pct=100 * v[peq].sum() / T, fpm_hab_mais_pobre=v[q5 == 5].sum() / pop[q5 == 5].sum(), fpm_hab_menos_pobre=v[q5 == 1].sum() / pop[q5 == 1].sum(), gini_fpm=gini(pc, pop), gini_receita=gini(tot[ok], pop[ok]),
             nao_pagam_adm_e_camara=int(((v + d.rec_tributaria_propria_r) < d.admleg_r).sum()))
    if extra is not None:
        t = dif + extra; r |= dict(ganham_com_fundeb=int((t > 1).sum()), perdem_com_fundeb=int((t < -1).sum()), perdem_mais_20pct_com_fundeb=int((t / R < -.2).sum()), muda_de_sinal=int((np.sign(t) != np.sign(dif))[dif.abs() > 1].sum()))
    return r


def sorteio_pesos(d, n=4000, bloco=500):
    """Pesos sorteados sem preferência (Dirichlet 1) e custo de escala entre zero e o teto: em quantos sorteios cada cidade ganha?"""
    g = np.random.default_rng(SEMENTE); T = d.fpm_atual.sum(); ok = np.isfinite(partes(d)).all(axis=1); at = d.fpm_atual.values[ok]; R = at.sum(); pop = d.pop2025.values[ok].astype(float); X = partes(d)[ok]; peq = pop <= 5000; pb = (grupos_pobreza(d) == 5).values[ok]; gan = {"sem": np.zeros(ok.sum()), "com": np.zeros(ok.sum())}; lin = []
    vals = {"sem": [], "com": []}
    for m in ("sem", "com"):
        for i in range(0, n, bloco):
            W = g.dirichlet(np.ones(len(COMP)), bloco).T
            if m == "sem": Y = X @ W
            else:                                                                   # cada critério volta a somar 1 depois do custo de escala, como nos cenários fixos (correção C16, achado A13)
                e = g.uniform(0, 1, bloco); K = np.exp(np.log(escala(pop))[:, None] * e); Y = (X @ (W / (X.T @ K))) * K
            Y = Y / Y.sum(0) * R; gan[m] += (Y > at[:, None]).sum(1); vals[m].append((100 * (Y[peq].sum(0) / at[peq].sum() - 1), (Y > at[:, None]).sum(0), 100 * (Y[pb].sum(0) / at[pb].sum() - 1), W[1]))
        a, b, c5, wp = (np.concatenate(z) for z in zip(*vals[m])); f = 100 * gan[m] / n
        lin.append(dict(custo_de_escala="nenhum" if m == "sem" else "de zero a todo o medido na Fase III", sorteios=n, sempre_ganham=int((f >= 95).sum()), sempre_perdem=int((f <= 5).sum()), depende=int(((f > 5) & (f < 95)).sum()), var_ate5mil_min=a.min(), var_ate5mil_p2_5=np.quantile(a, .025), var_ate5mil_mediana=np.median(a), var_ate5mil_p97_5=np.quantile(a, .975), var_ate5mil_max=a.max(), ganham_min=int(b.min()), ganham_max=int(b.max()), mais_pobre_ganha_pct_sorteios=100 * (c5 > 0).mean(), var_mais_pobre_p2_5=np.quantile(c5, .025), var_mais_pobre_mediana=np.median(c5), var_mais_pobre_p97_5=np.quantile(c5, .975)))
    o = pd.DataFrame({"cod_ibge": d.cod_ibge}); 
    for m in gan: z = np.full(len(d), np.nan); z[ok] = 100 * gan[m] / n; o[f"ganha_pct_sorteios_{m}_escala"] = z
    c = lambda s: np.select([s.isna(), s >= 95, s <= 5], ["sem dados", "ganha em 95% ou mais", "perde em 95% ou mais"], "depende dos pesos"); o["situacao_sem_escala"], o["situacao_com_escala"] = c(o.ganha_pct_sorteios_sem_escala), c(o.ganha_pct_sorteios_com_escala)
    return pd.DataFrame(lin), o


def escala_necessaria(d):
    """Quantas vezes o custo extra medido na Fase III seria preciso para as cidades de até 5 mil habitantes receberem, por cada critério, o que já recebem?"""
    peq = d.pop2025 <= 5000; at = d.fpm_atual[peq].sum(); L = []
    for n, w in [("Pesos centrais", PESOS)] + [("Só " + COMP[k].lower(), np.eye(6)[i]) for i, k in enumerate(COMP)]:
        f = lambda e: repartir(d, partes(d, e) @ w)[peq].sum() / at; lo, hi = 0., 6.
        for _ in range(60): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < 1 else (lo, m)
        q = (grupos_pobreza(d) == 5).values; r5 = lambda e: 100 * (repartir(d, partes(d, e) @ w)[q].sum() / d.fpm_atual[q].sum() - 1)
        L.append(dict(criterio=n, var_mais_pobre_sem_escala_pct=r5(0), var_mais_pobre_escala_inteira_pct=r5(1), var_sem_escala_pct=100 * (f(0) - 1), var_escala_inteira_pct=100 * (f(1) - 1), vezes_o_custo_da_fase3_para_empatar=lo))
    return pd.DataFrame(L)


def outros_criterios(d):
    """Critérios fora do sorteio, que poderiam favorecer cidades pequenas: território, população rural e parte igual por cidade. Entram com uma fatia do fundo, no lugar de parte dos pesos centrais."""
    peq = (d.pop2025 <= 5000).values; at = d.fpm_atual[peq].sum(); q = d.pobreza22.notna(); T = d.fpm_atual[q].sum(); L = []
    for n, w in (("Área do território", d.area_km2), ("População rural", d.pop2025 * (1 - d.urb22)), ("Parte igual para cada cidade", pd.Series(1., index=d.index))):
        w = (w / w[q].sum()).values
        for e in (0, 1):
            f = lambda h: repartir(d, (1 - h) * partes(d, e) @ PESOS + h * w)[peq].sum() / at; x = np.nan
            if f(1.) >= 1:
                lo, hi = 0., 1.
                for _ in range(50): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < 1 else (lo, m)
                x = lo
            L.append(dict(criterio=n, custo_de_escala="inteiro" if e else "nenhum", parte_ate5mil_no_criterio_pct=100 * np.nansum(np.where(peq & q, w, 0)), var_com_10pct_do_fundo=100 * (f(.1) - 1), var_com_20pct_do_fundo=100 * (f(.2) - 1), var_com_30pct_do_fundo=100 * (f(.3) - 1), fatia_do_fundo_para_empatar_pct=100 * x, valor_por_cidade_para_empatar_mi=x * T / q.sum() / 1e6 if n.startswith("Parte") else np.nan))
    return pd.DataFrame(L)


def passado(d):
    """E se o crescimento real do fundo de 2018 a 2025 tivesse ido só para quem estava abaixo do alvo? Ninguém fica abaixo do valor real de 2018."""
    m = D.ler("fpm_mensal_2018_2026", "fase2"); f = pd.read_parquet(config.INTERIM / "ipca_fatores_anuais.parquet").set_index("ano").fator_para_base; T = d.fpm_atual.sum(); piso = d.cod_ibge.map(m[m.ano == 2018].groupby("cod_ibge").fpm_creditado.sum() * f[2018]).fillna(0.).values; peq = (d.pop2025 <= 5000).values; pop = d.pop2025.values.astype(float); at = d.fpm_atual.values; L = [dict(destino="como foi", fpm_hab_ate5mil=at[peq].sum() / pop[peq].sum(), gini_fpm=gini(at / pop, pop), distorcao_eliminada_pct=np.nan, recebem_menos_que_em_2018=int((at < piso - 1).sum()), var_ate5mil_sobre_2018_pct=100 * (at[peq].sum() / piso[peq].sum() - 1))]
    for n, e, w in (("igual por habitante", 0, np.eye(6)[0]), ("necessidades com metade da escala", .5, PESOS)):
        a = repartir(d, partes(d, e) @ w).values; x = encher(piso, a, T); L.append(dict(destino=n, fpm_hab_ate5mil=x[peq].sum() / pop[peq].sum(), gini_fpm=gini(x / pop, pop), distorcao_eliminada_pct=100 * (1 - np.abs(x - a).sum() / np.abs(at - a).sum()), recebem_menos_que_em_2018=int((x < piso - 1).sum()), var_ate5mil_sobre_2018_pct=100 * (x[peq].sum() / piso[peq].sum() - 1), recebem_menos_que_em_2025=int((x < at - 1).sum())))
    o = pd.DataFrame(L); o["fundo_2018_bi"], o["fundo_2025_bi"] = piso.sum() / 1e9, T / 1e9; return o


# ---------------------------------------------------------------- 3. redução gradual
def crescimento_real():
    m = D.ler("fpm_mensal_2018_2026", "fase2"); f = pd.read_parquet(config.INTERIM / "ipca_fatores_anuais.parquet").set_index("ano").fator_para_base; t = m[m.ano <= 2025].groupby("ano").fpm_creditado.sum(); f = f.reindex(t.index)
    o = pd.DataFrame({"ano": t.index, "fpm_nominal_bi": t.values / 1e9, "fpm_real_bi": (t * f).values / 1e9}); o["cresc_real_pct"] = 100 * o.fpm_real_bi.pct_change(); return o


def encher(piso, alvo, T):
    """Maior lambda tal que soma de max(piso, lambda x alvo) = T."""
    lo, hi = 0., 50.
    for _ in range(100): m = (lo + hi) / 2; lo, hi = (m, hi) if np.maximum(piso, m * alvo).sum() < T else (lo, m)
    x = np.maximum(piso, lo * alvo); return x * T / x.sum()


def trajetoria(d, alvo, modo, anos=30, g=0., prazo=10, perda=.01):
    x0 = d.fpm_atual.values.astype(float); T0 = x0.sum(); p = alvo.values / T0; R = d.rec_corrente_bruta_r.fillna(d.rec_m).fillna(np.inf).values; X = [x0]
    for t in range(1, anos + 1):
        T = T0 * (1 + g) ** t
        if modo == "linear": a = min(1, t / prazo); x = T * ((1 - a) * x0 / T0 + a * p)
        elif modo == "so_crescimento": x = encher(x0, p * T, T)
        elif modo == "perda_maxima": x = encher(np.maximum(0, X[-1] - perda * np.where(np.isfinite(R), R, 0)), p * T, T)
        X.append(x)
    return np.array(X)


def transicoes(d, s):
    """Nove combinações de caminho e destino; população parada em 2025."""
    R = d.rec_corrente_bruta_r.values; pop = d.pop2025.values.astype(float); peq = pop <= 5000; T0 = d.fpm_atual.sum(); L = []; M = {}
    ALVOS = {"igual por habitante": s.P1_por_habitante, "necessidades": s.P2_necessidades, "necessidades com metade da escala": s.P2c_meia_escala}
    CAM = {"linear em 10 anos, fundo parado": dict(modo="linear"), "linear em 20 anos, fundo parado": dict(modo="linear", prazo=20), "perda de até 1% da receita por ano": dict(modo="perda_maxima"), "perda de até 0,5% da receita por ano": dict(modo="perda_maxima", perda=.005), "ninguém perde, fundo cresce 1% ao ano": dict(modo="so_crescimento", g=.01), "ninguém perde, fundo cresce 2% ao ano": dict(modo="so_crescimento", g=.02), "ninguém perde, fundo cresce 4% ao ano": dict(modo="so_crescimento", g=.04)}
    for na, a in ALVOS.items():
        p = a.values / T0; D0 = np.abs(d.fpm_atual.values / T0 - p).sum() / 2
        for nc, k in CAM.items():
            X = trajetoria(d, a, **k); M[(na, nc)] = X
            for t in (1, 5, 10, 15, 20, 30):
                x = X[t]; T = x.sum(); dt = np.abs(x / T - p).sum() / 2; an = (x - X[t - 1]) / R; ac = (x - X[0]) / R
                L.append(dict(destino=na, caminho=nc, ano=t, distorcao_eliminada_pct=100 * (1 - dt / D0), gini_fpm=gini(x / pop, pop), fpm_hab_ate5mil=x[peq].sum() / pop[peq].sum(), var_real_ate5mil_pct=100 * (x[peq].sum() / X[0][peq].sum() - 1), maior_perda_no_ano_pct_receita=-100 * np.nanmin(an), perdem_mais_2pct_no_ano=int((an < -.02).sum()), perdem_mais_10pct_acumulado=int((ac < -.10).sum()), perdem_mais_20pct_acumulado=int((ac < -.20).sum())))
    r = pd.DataFrame(L); lam = d.fpm_atual.values / s.P2c_meia_escala.values
    c = [dict(crescimento_real_pct=100 * g, destino=n, anos_mediana_quem_perderia=float(np.median(np.log(z[z > 1]) / np.log(1 + g))), anos_p90=float(np.quantile(np.log(z[z > 1]) / np.log(1 + g), .9)), anos_max=float(np.log(z.max()) / np.log(1 + g))) for n, a in ALVOS.items() for z in [d.fpm_atual.values / a.values] for g in (.01, .02, .03, .04)]
    return r, pd.DataFrame(c), M


def faixa_fase6(d, s):
    """Quantas cidades têm mudança e porte dentro do que a Fase VI mediu (8,5 a 61 mil hab., até 33% de FPM)? Despesa: +2,1% para +10%."""
    e = D.ler("serra_efeito_fixo", "fase6").set_index("variavel"); L = []
    for c in s.columns[1:]:
        v = s[c] / d.fpm_atual - 1; por = d.pop2025.between(8490, 61128) & ~d.capital; amp = v.abs() <= .33; q = por & amp & d.desp.notna(); k = np.log1p(v[q].clip(-.33, .33)) / np.log(1.1); base = d.desp[q]
        L.append(dict(cenario=NOMES[c], no_porte=int(por.sum()), no_porte_e_tamanho=int(q.sum()), pct_dos_municipios=100 * q.mean(), fpm_muda_bi=(v[q] * d.fpm_atual[q]).abs().sum() / 1e9, despesa_muda_bi=(base * k.abs() * e.efeito_10pct["l_desp"]).sum() / 1e9, despesa_muda_ic_inf=(base * k.abs() * e.ic_inf["l_desp"]).sum() / 1e9, despesa_muda_ic_sup=(base * k.abs() * e.ic_sup["l_desp"]).sum() / 1e9))
    return pd.DataFrame(L)


def por_grupo(d, s, chave, nome):
    L = []
    for c in s.columns:
        t = pd.DataFrame(dict(g=chave, n=s[c], a=d.fpm_atual, p=d.pop2025, r=d.rec_corrente_bruta_r)); t["dif"] = t.n - t.a; t["rel"] = 100 * t.dif / t.r; h = t.groupby("g", observed=True); o = h.agg(municipios=("n", "size"), ganham=("dif", lambda x: int((x > 1).sum())), perdem=("dif", lambda x: int((x < -1).sum())), fpm_bi=("n", lambda x: x.sum() / 1e9), dif_bi=("dif", lambda x: x.sum() / 1e9), impacto_mediano_receita_pct=("rel", "median")).reset_index(names=nome)
        o["fpm_hab"] = (h.n.sum() / h.p.sum()).values; o["variacao_pct"] = (100 * (h.n.sum() / h.a.sum() - 1)).values; L.append(o.assign(cenario=NOMES[c]))
    return pd.concat(L, ignore_index=True)


def rodar(d):
    s = cenarios(d); q5 = grupos_pobreza(d); dif = s.sub(d.fpm_atual, axis=0); F, r, caixa = efeito_fundeb(d, dif, D.fundeb_estados())
    res = pd.DataFrame([resumo(d, s[c], NOMES[c], q5, F[c]) for c in s]); D.salvar(res, "fpm_resumo")
    D.salvar(por_grupo(d, s, d.faixa.astype(str), "faixa"), "fpm_por_faixa"); D.salvar(por_grupo(d, s, d.uf, "uf"), "fpm_por_estado"); D.salvar(por_grupo(d, s, q5.map({0: "sem dado", 1: "1 (menos pobre)", 2: "2", 3: "3", 4: "4", 5: "5 (mais pobre)"}), "quinto_de_pobreza"), "fpm_por_pobreza")
    D.salvar(pd.DataFrame([dict(cenario=NOMES[c], retencao_pct_do_fpm=100 * r, fundeb_muda_entre_estados_bi=caixa[c].clip(lower=0).sum() / 1e9, saldo_para_redes_estaduais_bi=(caixa[c].sum() - F[c].sum()) / 1e9) for c in s.columns[1:]]), "fpm_fundeb")
    lin, som = sorteio_pesos(d); D.salvar(lin, "fpm_sorteio_pesos"); D.salvar(escala_necessaria(d), "fpm_escala_de_empate"); D.salvar(outros_criterios(d), "fpm_outros_criterios"); D.salvar(crescimento_real(), "fpm_crescimento_real"); D.salvar(passado(d), "gradual_passado"); D.salvar(faixa_fase6(d, s), "fpm_alcance_da_fase6")
    ids = d[["cod_ibge", "municipio", "uf", "regiao", "faixa", "pop2025", "pobreza22", "rec_corrente_bruta_r", "ano_dca"]].copy(); ids["quinto_de_pobreza"] = q5
    M = pd.concat([ids, s.add_prefix("fpm_"), dif.iloc[:, 1:].add_prefix("dif_"), F.iloc[:, 1:].add_prefix("fundeb_"), (100 * dif.iloc[:, 1:].div(d.rec_corrente_bruta_r, axis=0)).add_prefix("pct_receita_")], axis=1).merge(som, on="cod_ibge"); D.salvar(M, "fpm_municipios")
    t, c, X = transicoes(d, s); D.salvar(t, "gradual_trajetorias"); D.salvar(c, "gradual_tempo_ate_igualar"); pq = (d.pop2025 <= 5000).values; p = s.P2c_meia_escala.values / d.fpm_atual.sum(); D0 = np.abs(d.fpm_atual.values / d.fpm_atual.sum() - p).sum(); D.salvar(pd.DataFrame([dict(caminho=k[1], ano=a, distorcao_eliminada_pct=100 * (1 - np.abs(x / x.sum() - p).sum() / D0), fpm_hab_ate5mil=x[pq].sum() / d.pop2025[pq].sum()) for k, v in X.items() if k[0] == "necessidades com metade da escala" for a, x in enumerate(v)]), "gradual_ano_a_ano"); K = {("necessidades com metade da escala", "linear em 10 anos, fundo parado"): "linear10", ("necessidades com metade da escala", "ninguém perde, fundo cresce 2% ao ano"): "sem_perda_2pct", ("necessidades com metade da escala", "perda de até 1% da receita por ano"): "perda_1pct"}
    o = d[["cod_ibge", "municipio", "uf", "pop2025", "fpm_atual"]].copy()
    for k, n in K.items():
        for a in (5, 10, 20): o[f"{n}_ano{a}"] = X[k][a]
    D.salvar(o, "gradual_municipios"); return s
