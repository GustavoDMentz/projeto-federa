"""Simulações 4 e 5 da Fase VII: estruturas administrativas compartilhadas e fusões hipotéticas.

Três leituras do mesmo ganho, sempre separadas:
  contábil    = o grupo passaria a gastar, por habitante, como uma cidade do tamanho somado (curva só com a população);
  mesma receita = ganho de escala quando população E receita se somam (curva com as duas), porque o gasto segue o dinheiro;
  realizável  = parte da anterior que cabe no tempo: pessoal só cai por saídas sem reposição, há custo de transição e de coordenação."""
from __future__ import annotations
import numpy as np
import pandas as pd
import statsmodels.api as sm
from . import fpm, fase7_dados as D
from .fase2_cenarios import regra_tcu

F = ["leg", "adm", "saude", "educ", "outras"]; NOMEF = dict(leg="Câmara", adm="Administração", saude="Saúde", educ="Educação", outras="Demais áreas"); CORTE = 30564; SEM = 20261229; N = 2000; ANOS = (1, 5, 10, 20)
CADEIRAS = [(15e3, 9), (30e3, 11), (50e3, 13), (80e3, 15), (12e4, 17), (16e4, 19), (3e5, 21), (45e4, 23), (6e5, 25), (75e4, 27), (9e5, 29), (105e4, 31), (12e5, 33), (135e4, 35), (15e5, 37), (18e5, 39), (24e5, 41), (3e6, 43), (4e6, 45), (5e6, 47), (6e6, 49), (7e6, 51), (8e6, 53), (np.inf, 55)]
SUPOSICOES = dict(compartilhavel=(.30, .70), saidas_por_ano=(.02, .05), captura_outros_gastos=(.5, 1.), coordenacao=(.02, .10), transicao=(.05, .20), camara=(0., 1.))
cadeiras = lambda p: np.array([c for _, c in CADEIRAS])[np.searchsorted([a for a, _ in CADEIRAS], np.asarray(p, float), side="left")]


# ---------------------------------------------------------------- curvas de custo
def elasticidades(d):
    """Repete a especificação da Fase II (log, renda, urbanização, densidade, idade, Estado, erros por Estado), até e acima de 30.564 habitantes, sem e com receita."""
    x = d.assign(lpop=np.log(d.pop2025), lrec=np.log(d.rec_m), lrenda=np.log(d.renda_dom_pc_media_2022), ldens=np.log(d.densidade_hab_km2)); L = []; V = {}
    for f in F:
        y = np.log(x[f + "_m"].where(x[f + "_m"] > 0))
        for g, m in (("até 30,6 mil", x.pop2025 <= CORTE), ("acima de 30,6 mil", (x.pop2025 > CORTE) & ~x.capital)):
            for r in (False, True):
                c = ["lpop"] + (["lrec"] if r else []) + ["lrenda", "urb22", "ldens", "idosos22"]; X = sm.add_constant(pd.concat([x[c], pd.get_dummies(x.uf, drop_first=True, dtype=float)], axis=1)); ok = m & y.notna() & X.notna().all(axis=1) & np.isfinite(X).all(axis=1); X = X.loc[ok]; X = X.loc[:, (X != 0).any()]
                a = sm.OLS(y[ok], X).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(x.uf[ok])[0]}); k = ["lpop"] + (["lrec"] if r else []); C = a.cov_params().loc[k, k].values; b = a.params[k].values; e = np.sqrt(C.sum()); V[(f, g, r)] = (b, C)
                L.append(dict(funcao=NOMEF[f], porte=g, com_receita=r, populacao=b[0], receita=b[1] if r else np.nan, soma=b.sum(), soma_ic_inf=b.sum() - 1.96 * e, soma_ic_sup=b.sum() + 1.96 * e, municipios=int(ok.sum()), r2=a.rsquared, economia_ao_dobrar_pct=100 * (1 - 2 ** (b.sum() - 1))))
    return pd.DataFrame(L), V


def nivel(P, e1, e2):
    """Log do custo da curva: inclinação e1 até 30.564 habitantes e e2 acima."""
    l, c = np.log(P), np.log(CORTE); return e1 * np.minimum(l, c) + e2 * np.maximum(l - c, 0)


def economia(G, P, A, e1, e2):
    """Economia por grupo = soma dos gastos - gasto previsto do grupo, com a intensidade média (por habitante) dos membros.

    G = índice do grupo; e1, e2 podem ser vetores (sorteios). Com população e receita somando juntas, e = soma das elasticidades."""
    e1, e2 = np.atleast_1d(e1)[:, None], np.atleast_1d(e2)[:, None]; n = G.max() + 1; S = lambda v: np.apply_along_axis(lambda r: np.bincount(G, r, n), 1, v) if v.ndim == 2 else np.bincount(G, v, n)
    PT = np.bincount(G, P, n); u = A * np.exp(-nivel(P, e1, e2)); novo = np.exp(nivel(PT, e1, e2)) * S(u * P) / PT; return S(A) - novo


# ---------------------------------------------------------------- agrupamentos
def agrupar(d, V, participa, alvo, km_max=None, max_membros=None, teto=np.inf):
    """Junta, da menor para a maior, unidades vizinhas do mesmo Estado até cada uma chegar ao alvo. A sede é a maior cidade do grupo."""
    i = d.set_index("cod_ibge"); P, U = i.pop2025.to_dict(), i.uf.to_dict(); lon, lat = i.lon.to_dict(), i.lat.to_dict(); part = set(d.cod_ibge[participa & d.lon.notna()]); g = {c: [c] for c in part}; dono = {c: c for c in part}; pop = {c: P[c] for c in part}; parado = set(); dist = lambda a, b: D.km(lon[a], lat[a], lon[b], lat[b])
    while True:
        ab = [c for c in g if pop[c] < alvo and c not in parado]
        if not ab: break
        a = min(ab, key=lambda c: (pop[c], c)); viz = {dono[v] for m in g[a] for v in V.get(m, ()) if v in part and U[v] == U[a]} - {a}; op = []
        for b in viz:
            sede = max((a, b), key=lambda c: (P[c], c)); m = g[a] + g[b]
            if pop[a] + pop[b] > teto or (max_membros and len(m) > max_membros) or (km_max and max(dist(sede, z) for z in m) > km_max): continue
            op.append((dist(a, b), b, sede, m))
        if not op: parado.add(a); continue
        _, b, sede, m = min(op, key=lambda t: t[:2]); s = pop[a] + pop[b]
        for z in (a, b): g.pop(z); pop.pop(z)
        g[sede] = m; pop[sede] = s; parado -= {a, b}
        for z in m: dono[z] = sede
    return d.cod_ibge.map(dono).fillna(d.cod_ibge).astype(int)


def pec188(d, V):
    """Regra da PEC 188/2019: até 5 mil habitantes no Censo e impostos do art. 156 abaixo de 10% da receita; vai para o vizinho com melhor índice; até três por incorporador."""
    imp = d[["iptu", "itbi", "iss"]].sum(axis=1, min_count=1); ind = imp / d.rec_corrente_bruta_r; cand = (d.pop_censo2022 <= 5000) & (ind < .10); sem = (d.pop_censo2022 <= 5000) & ind.isna(); i = dict(zip(d.cod_ibge, ind)); U = dict(zip(d.cod_ibge, d.uf)); C = set(d.cod_ibge[cand]); cap = set(d.cod_ibge[d.capital]); dono = {c: c for c in d.cod_ibge}; vagas = {}
    pares = sorted(((i[v], v, c) for c in C for v in V.get(c, ()) if v not in C and v not in cap and U[v] == U[c] and pd.notna(i[v])), key=lambda t: (-t[0], t[1], -d_pop(d, t[2]))); feito = set()
    for _, v, c in pares:
        if c in feito or vagas.get(v, 0) >= 3: continue
        dono[c] = v; vagas[v] = vagas.get(v, 0) + 1; feito.add(c)
    return d.cod_ibge.map(dono), dict(candidatos=len(C), sem_dado=int(sem.sum()), absorvidos=len(feito), sem_vizinho_ou_vaga=len(C - feito), incorporadores=len(vagas), indice=ind)


_POP = {}
def d_pop(d, c):
    if not _POP: _POP.update(zip(d.cod_ibge, d.pop2025))
    return _POP[c]


# ---------------------------------------------------------------- economias
def sorteios(V, n=N, sup=SUPOSICOES):
    g = np.random.default_rng(SEM); U = {k: g.uniform(*v, n) if v[0] < v[1] else np.full(n, v[0]) for k, v in sup.items()}; E = {}
    for (f, p, r), (b, C) in V.items(): E[(f, p, r)] = g.multivariate_normal(b, C, n).sum(1)
    return U, E


def no_tempo(A, pot, pes, h, U, compart=1.):
    """Economia líquida no ano h. Pessoal: até onde as saídas sem reposição alcançam. Outros gastos: captura parcial, em três anos."""
    falta = np.clip(pot / np.where(A > 0, A, np.nan), 0, 1); falta = np.nan_to_num(falta); sai = 1 - (1 - U["saidas_por_ano"][:, None]) ** h
    return A * (pes * np.minimum(falta, sai) + (1 - pes) * falta * U["captura_outros_gastos"][:, None] * min(1, h / 3))


faixa95 = lambda v: dict(central=np.median(v), ic_inf=np.quantile(v, .05), ic_sup=np.quantile(v, .95))


def compartilhar(d, V, viz, S):
    """Simulação 4. Só entra a parte de apoio da administração (contabilidade, compras, pessoal, sistemas, cadastro); prefeito, secretários e Câmara ficam."""
    U, E = S; med = {k: np.array([(V[k][0]).sum()]) for k in V}; L, M = [], None
    for nome, corte, alvo, dist, mm in (("até 20 mil hab., grupos de 50 mil", 20000, 50000, 60, 8), ("até 10,2 mil hab., grupos de 30 mil", 10188, 30000, 60, 8), ("até 5 mil hab., grupos de 20 mil", 5000, 20000, 60, 8), ("até 50 mil hab., grupos de 100 mil", 50940, 100000, 80, 12), ("até 20 mil hab., só a 30 km da sede", 20000, 50000, 30, 8)):
        q = (d.pop2025 <= corte) & ~d.capital & d.adm_m.gt(0) & d.rec_m.gt(0); g = agrupar(d, viz, q, alvo, dist, mm, 1.5 * alvo); x = d.assign(g=g)[q]; n = x.groupby("g").cod_ibge.transform("size"); x = x[n > 1]; G, sedes = pd.factorize(x.g); A, P = x.adm_m.values, x.pop2025.values.astype(float); pes = np.average(x.pct_pessoal.fillna(x.pct_pessoal.median()), weights=A); a, b = "até 30,6 mil", "acima de 30,6 mil"
        c1 = economia(G, P, A, med[("adm", a, False)], med[("adm", b, False)])[0]; c2 = economia(G, P, A, med[("adm", a, True)], med[("adm", b, True)])[0]; AG = np.bincount(G, A)
        s = U["compartilhavel"][:, None]; C1 = (s * economia(G, P, A, E[("adm", a, False)], E[("adm", b, False)])).sum(1); p2 = economia(G, P, A, E[("adm", a, True)], E[("adm", b, True)]); C2 = (s * p2).sum(1); o = dict(cenario=nome, municipios=len(x), grupos=len(sedes), sozinhos=int(q.sum() - len(x)), pop_mi=P.sum() / 1e6, pop_mediana_grupo=float(np.median(np.bincount(G, P))), adm_bi=A.sum() / 1e9)
        o |= {f"contabil_{k}": v / 1e9 for k, v in faixa95(C1).items()} | {f"mesma_receita_{k}": v / 1e9 for k, v in faixa95(C2).items()}
        for h in ANOS:
            r = (s * (no_tempo(AG[None], p2, pes, h, U) - U["coordenacao"][:, None] * AG[None])).sum(1); o |= {f"realizavel_ano{h}_{k}": v / 1e9 for k, v in faixa95(r).items()} | {f"prob_positiva_ano{h}": float((r > 0).mean())}
        t = (U["transicao"][:, None] * s * AG[None]).sum(1); o |= {f"transicao_unica_{k}": v / 1e9 for k, v in faixa95(t).items()}; L.append(o)
        if M is None:
            real = (s * (no_tempo(AG[None], p2, pes, 10, U) - U["coordenacao"][:, None] * AG[None])); nome_sede = dict(zip(d.cod_ibge, d.municipio)); W = x[["cod_ibge", "municipio", "uf", "pop2025", "adm_m"]].copy(); W["sede_do_grupo"] = x.g.map(nome_sede); W["cod_sede"] = x.g; W["membros"] = n[n > 1]; W["pop_grupo"] = np.bincount(G, P)[G]; parte = A / AG[G]
            W["economia_contabil"], W["economia_mesma_receita"], W["economia_realizavel_ano10"] = .5 * c1[G] * parte, .5 * c2[G] * parte, np.median(real, axis=0)[G] * parte; M = W; esc = real
    return pd.DataFrame(L), M


def fpm_pela_lei(d, dono, u, b):
    """FPM pela regra legal pura antes e depois. A cota do Estado é fixa: o que as cidades fundidas perdem vai para as outras do mesmo Estado."""
    T = d.fpm_atual.sum(); a = regra_tcu(d, T, u, b); x = d.assign(dono=dono.values, tp=d.tcu_pop.fillna(d.pop2025)); w = x.groupby("dono").agg(uf=("uf", "first"), capital=("capital", "max"), tcu_pop=("tp", "sum"), pop2025=("pop2025", "sum")).reset_index(); return a, w, regra_tcu(w, T, u, b)


def fundir(d, V, viz, S, so=None):
    from .fase7_fpm import pib_estados
    U, E = S; N = len(U["camara"]); u, b = pib_estados(d); med = {k: np.array([V[k][0].sum()]) for k in V}; a_, b_ = "até 30,6 mil", "acima de 30,6 mil"; L, LF, tabs = [], [], {}; todos = ~d.capital & d.lon.notna(); dono_pec, info = pec188(d, viz); info.pop("indice")
    REG = {"PEC 188: até 5 mil e impostos abaixo de 10%": dono_pec, "Todas até 5 mil hab.": agrupar(d, viz, todos, 5000.01), "Todas até 10 mil hab.": agrupar(d, viz, todos, 10000.01), "Todas até 20 mil hab.": agrupar(d, viz, todos, 20000.01)}
    ALVO = dict(zip(REG, (5000, 5000.01, 10000.01, 20000.01)))
    for nome, dono in REG.items():
        if so and nome != so: continue
        a, w, nv = fpm_pela_lei(d, dono, u, b); tam = dono.map(dono.value_counts()); m = tam > 1; x = d[m].assign(g=dono[m], a=a[m]); W = w.assign(novo=nv.values).set_index("dono"); at = a.groupby(dono).sum(); W["antes"] = at; W["n"] = dono.value_counts(); W["dif"] = W.novo - W.antes; f = W[W.n > 1]; r = W[W.n == 1]; T = d.fpm_atual.sum()
        assert abs(W.dif.sum()) < 1, "a fusão não preserva o FPM nacional"
        for k in F: x[k + "_m"] = x[k + "_m"].where(x[k + "_m"] > 0)
        falta = {NOMEF[k]: int(x[k + "_m"].isna().sum()) for k in F}; ser = x[[k + "_m" for k in F]].notna().all(axis=1) & x.rec_m.notna(); boas = ser.groupby(x.g).transform("all"); y = x[boas]; G, sedes = pd.factorize(y.g); P = y.pop2025.values.astype(float); PT = np.bincount(G, P); absv = (y.cod_ibge != y.g).values; pes = np.average(y.pct_pessoal.fillna(y.pct_pessoal.median()), weights=y.desp_m)
        o = dict(cenario=nome, municipios_antes=len(d), municipios_depois=len(W), extintos=int(m.sum() - len(f)), unidades_novas=len(f), pop_envolvida_mi=d.pop2025[m].sum() / 1e6, pop_absorvida_mi=x.pop2025[x.cod_ibge != x.g].sum() / 1e6, fpm_antes_bi=f.antes.sum() / 1e9, fpm_depois_bi=f.novo.sum() / 1e9, fpm_perdido_bi=-f.dif.sum() / 1e9, outras_que_ganham=int((r.dif > 1).sum()), unidades_que_perdem_fpm=int((f.dif < -1).sum()), municipios_sem_gasto_completo=int((~boas).sum()), gasto_envolvido_bi=y.desp_m.sum() / 1e9)
        z = x[x.cod_ibge != x.g]; s = d.set_index("cod_ibge").loc[z.g]; km = D.km(z.lon.values, z.lat.values, s.lon.values, s.lat.values); o |= dict(km_mediana_ate_a_sede=float(np.median(km)), km_p90=float(np.quantile(km, .9)), pop_absorvida_a_mais_de_30km_pct=100 * z.pop2025.values[km > 30].sum() / z.pop2025.sum())
        tot = {q: 0. for q in ("c", "m")}; R = {h: 0. for h in ANOS}; Rs = 0.; unid = np.zeros(len(sedes)); c10 = np.zeros((N, len(sedes)))
        for k in F:
            A = y[k + "_m"].values; AG = np.bincount(G, A); c = economia(G, P, A, E[(k, a_, False)], E[(k, b_, False)]); p = economia(G, P, A, E[(k, a_, True)], E[(k, b_, True)]); C, M_ = c.sum(1), p.sum(1); tot["c"] = tot["c"] + C; tot["m"] = tot["m"] + M_; l = dict(cenario=nome, funcao=NOMEF[k], gasto_bi=A.sum() / 1e9) | {f"contabil_{q}": v / 1e9 for q, v in faixa95(C).items()} | {f"mesma_receita_{q}": v / 1e9 for q, v in faixa95(M_).items()} | dict(contabil_pct=100 * np.median(C) / A.sum(), mesma_receita_pct=100 * np.median(M_) / A.sum())
            if k == "leg":                                                       # entre a curva com receita e a conta institucional (some a Câmara absorvida, entram as cadeiras que o novo tamanho permite)
                sede = np.zeros(len(sedes)); np.add.at(sede, G[~absv], A[~absv]); Ps = np.zeros(len(sedes)); np.add.at(Ps, G[~absv], P[~absv]); some = np.bincount(G, A * absv, len(sedes)); mais = (cadeiras(PT) - cadeiras(Ps)) * sede / cadeiras(Ps); pot = np.maximum(some - mais, 0); ano = {h: p + U["camara"][:, None] * (pot[None] - p) for h in ANOS}; l["camaras_extintas_bi"] = pot.sum() / 1e9; l["cadeiras_a_menos"] = int((np.bincount(G, cadeiras(P)) - cadeiras(PT)).sum())
            elif k == "adm": ano = {h: no_tempo(AG[None], p, pes, h, U) for h in ANOS}; tr = (U["transicao"][:, None] * np.bincount(G, A * absv, len(sedes))[None]).sum(1)
            else: ano = {h: np.zeros((N, len(sedes))) for h in ANOS}; Rs = Rs + np.median(M_)
            for h in ANOS: R[h] = R[h] + ano[h].sum(1)
            c10 += ano[10]; l |= {f"realizavel_ano10_{q}": v / 1e9 for q, v in faixa95(ano[10].sum(1)).items()}; LF.append(l)
        o |= {f"contabil_{q}": v / 1e9 for q, v in faixa95(tot["c"]).items()} | {f"mesma_receita_{q}": v / 1e9 for q, v in faixa95(tot["m"]).items()}
        for h in ANOS: o |= {f"realizavel_ano{h}_{q}": v / 1e9 for q, v in faixa95(R[h]).items()}
        o |= {f"transicao_unica_{q}": v / 1e9 for q, v in faixa95(tr).items()} | dict(servicos_pela_curva_com_receita_bi=Rs / 1e9, restam_abaixo_do_alvo=int((w.pop2025 < ALVO[nome]).sum()), restam_ate_5mil=int((w.pop2025 <= 5000).sum()))
        md = np.median(c10, axis=0); H = f.loc[sedes].assign(realizavel_ano10=md, extintos=np.bincount(G, absv)); H["saldo"] = H.dif + H.realizavel_ano10; o |= dict(unidades_avaliadas=len(H), unidades_saldo_negativo=int((H.saldo < 0).sum()), saldo_das_fundidas_bi=H.saldo.sum() / 1e9, fpm_perdido_das_avaliadas_bi=-H.dif.sum() / 1e9)
        L.append(o); tabs[nome] = (dono, W, H, a)
    if so: return pd.DataFrame(L)
    # municípios
    nm = dict(zip(d.cod_ibge, d.municipio)); O = d[["cod_ibge", "municipio", "uf", "pop2025", "pop_censo2022", "capital"]].copy(); O["impostos_art156_pct_receita"] = 100 * d[["iptu", "itbi", "iss"]].sum(axis=1, min_count=1) / d.rec_corrente_bruta_r
    for k, (nome, (dono, W, H, a)) in zip(("pec188", "ate5mil", "ate10mil", "ate20mil"), tabs.items()):
        O[f"{k}_cod_sede"] = dono.values; O[f"{k}_sede"] = dono.map(nm).values; O[f"{k}_papel"] = np.where(dono != d.cod_ibge, "absorvido", np.where(dono.map(W.n) > 1, "sede", "sem mudança")); O[f"{k}_fpm_da_unidade_antes"] = dono.map(W.antes).values; O[f"{k}_fpm_da_unidade_depois"] = dono.map(W.novo).values; O[f"{k}_economia_realizavel_ano10_da_unidade"] = dono.map(H.realizavel_ano10).values
    return pd.DataFrame(L), pd.DataFrame(LF), O, pd.DataFrame([info])


def referencia_externa(LF):
    """Lima e Leite (2021): áreas que se emanciparam nos anos 1990 passaram a gastar 7,4% a mais em administração e 11,1% a mais no Legislativo, por habitante, que as que tentaram e não conseguiram. Fundir seria o caminho inverso."""
    L = []
    for f, a in (("Câmara", .111), ("Administração", .074)):
        for _, r in LF[LF.funcao == f].iterrows(): L.append(dict(cenario=r.cenario, funcao=f, contabil_pct=r.contabil_pct, mesma_receita_pct=r.mesma_receita_pct, realizavel_ano10_pct=100 * r.realizavel_ano10_central / r.gasto_bi, inverso_do_estudo_pct=100 * a / (1 + a), inverso_do_estudo_bi=r.gasto_bi * a / (1 + a)))
    return pd.DataFrame(L)


def tornado(d, V, viz):
    """Move uma suposição por vez, com as outras no meio, e refaz o realizável do ano 10 (simulação 4 principal e fusão até 5 mil)."""
    meio = {k: (np.mean(v),) * 2 for k, v in SUPOSICOES.items()}; L = []; V0 = {k: (b, C * 0) for k, (b, C) in V.items()}
    def calc(sup):
        S = sorteios(V0, 1, sup); U, E = S; q = (d.pop2025 <= 20000) & ~d.capital & d.adm_m.gt(0) & d.rec_m.gt(0); x = d.assign(g=_G4)[q]; x = x[x.groupby("g").cod_ibge.transform("size") > 1]; G, _ = pd.factorize(x.g); A = x.adm_m.values; P = x.pop2025.values.astype(float); pes = np.average(x.pct_pessoal.fillna(x.pct_pessoal.median()), weights=A); p = economia(G, P, A, E[("adm", "até 30,6 mil", True)], E[("adm", "acima de 30,6 mil", True)]); AG = np.bincount(G, A); return float((U["compartilhavel"][:, None] * (no_tempo(AG[None], p, pes, 10, U) - U["coordenacao"][:, None] * AG[None])).sum() / 1e9)
    q = (d.pop2025 <= 20000) & ~d.capital & d.adm_m.gt(0) & d.rec_m.gt(0); _G4 = agrupar(d, viz, q, 50000, 60, 8, 75000); base = calc(meio); NM = dict(compartilhavel="Parte da administração que pode ser compartilhada (30% a 70%)", saidas_por_ano="Saídas de servidores sem reposição por ano (2% a 5%)", captura_outros_gastos="Captura do ganho nos outros gastos (50% a 100%)", coordenacao="Custo de coordenar o grupo (2% a 10%)")
    for k, n in NM.items(): lo, hi = (calc(meio | {k: (v, v)}) for v in SUPOSICOES[k]); L.append(dict(suposicao=n, central=base, com_o_menor_valor=lo, com_o_maior_valor=hi, amplitude=abs(hi - lo)))
    a = pd.DataFrame(L).assign(simulacao="Compartilhar, até 20 mil hab."); L = []; f = lambda sup: float(fundir(d, V0, viz, sorteios(V0, 1, sup), "Todas até 5 mil hab.").realizavel_ano10_central.iloc[0]); base = f(meio)
    for k, n in dict(camara="Câmara: da curva com receita à soma das Câmaras extintas", saidas_por_ano=NM["saidas_por_ano"], captura_outros_gastos=NM["captura_outros_gastos"]).items(): lo, hi = (f(meio | {k: (v, v)}) for v in SUPOSICOES[k]); L.append(dict(suposicao=n, central=base, com_o_menor_valor=lo, com_o_maior_valor=hi, amplitude=abs(hi - lo)))
    return pd.concat([a, pd.DataFrame(L).assign(simulacao="Fundir, até 5 mil hab.")], ignore_index=True)


def quadro(d):
    """Uma linha por simulação: o que é economia no papel, o que daria para realizar e o que é só troca de mãos."""
    f, a, z, c = D.ler("fpm_resumo").set_index("cenario"), D.ler("compartilhar_resumo"), D.ler("fusao_resumo"), D.ler("polos_resumo"); L = [dict(simulacao=n, economia_contabil_bi=0., mesma_receita_bi=0., realizavel_ano10_bi=0., realizavel_min_bi=0., realizavel_max_bi=0., muda_de_maos_bi=f.muda_de_maos_bi[n]) for n in f.index[1:]]
    L += [dict(simulacao="4. Compartilhar: " + r.cenario, economia_contabil_bi=r.contabil_central, mesma_receita_bi=r.mesma_receita_central, realizavel_ano10_bi=r.realizavel_ano10_central, realizavel_min_bi=r.realizavel_ano10_ic_inf, realizavel_max_bi=r.realizavel_ano10_ic_sup, transicao_unica_bi=r.transicao_unica_central, muda_de_maos_bi=0.) for r in a.itertuples()]
    L += [dict(simulacao="5. Fundir: " + r.cenario, economia_contabil_bi=r.contabil_central, mesma_receita_bi=r.mesma_receita_central, realizavel_ano10_bi=r.realizavel_ano10_central, realizavel_min_bi=r.realizavel_ano10_ic_inf, realizavel_max_bi=r.realizavel_ano10_ic_sup, transicao_unica_bi=r.transicao_unica_central, muda_de_maos_bi=r.fpm_perdido_bi) for r in z.itertuples()]
    L += [dict(simulacao=r.cenario, economia_contabil_bi=0., mesma_receita_bi=0., realizavel_ano10_bi=0., realizavel_min_bi=0., realizavel_max_bi=0., muda_de_maos_bi=r.saldo_que_muda_de_maos_bi) for r in c.itertuples()]; o = pd.DataFrame(L); g = d.desp_m.sum() / 1e9; o["realizavel_pct_da_despesa_municipal"] = 100 * o.realizavel_ano10_bi / g; o["despesa_municipal_bi"] = g; return o


def rodar(d):
    el, V = elasticidades(d); D.salvar(el, "escala_elasticidades"); viz = D.vizinhos(d.cod_ibge); S = sorteios(V); a, m = compartilhar(d, V, viz, S); D.salvar(a, "compartilhar_resumo"); D.salvar(m, "compartilhar_municipios")
    r, f, o, i = fundir(d, V, viz, S); D.salvar(r, "fusao_resumo"); D.salvar(f, "fusao_por_funcao"); D.salvar(o, "fusao_municipios"); D.salvar(i, "fusao_pec188_criterio"); D.salvar(referencia_externa(f), "fusao_referencia_externa"); D.salvar(tornado(d, V, viz), "compartilhar_sensibilidade")
