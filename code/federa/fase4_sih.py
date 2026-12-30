"""Fase IV com internações reais do SUS (SIH 2024, tabelas do TabNet): fluxos, dependência, quem presta e custos por residente.

Troca a suposição sobre a parcela que se interna fora (fase4_analises.fracao_fora) pelo que foi registrado.
Internação em outro Estado só é publicada como total de saída e de entrada; o par de cidades é estimado (ver `interestadual`)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import config
from .fase3_modelos import FXN
from .fase4_analises import AMB, custo_porte, fx, mp, realocar
from .fase4_bases import hav
from .fase4_dados import ler, salvar
from .fase4_datasus import RAWD
from .fase3_dados import amostra as amostra3
from .fase3_modelos import desenho, ols

MIN = 5                                                                        # fluxo publicado só com 5 ou mais internações
DEP, POLO_N, POLO_S = .8, 2000, .25                                            # dependente: 80% ou mais fora; polo: 2 mil internações de fora e 25% do total


def dados():
    b = ler("base_regional"); c7 = dict(zip(b.cod_ibge // 10, b.cod_ibge)); r = lambda n: pd.read_parquet(RAWD / f"{n}.parquet")
    M, T, Q, H = r("sih_residencia_x_internacao_2024"), r("sih_total_por_residencia_2024"), r("sih_total_por_internacao_2024"), r("sih_hospitais_2024")
    for d, k in ((M, ("origem", "destino")), (T, ("origem",)), (Q, ("destino",))):
        for c in k: d[c] = d[c].map(c7)
    ign = dict(residencia_ignorada=float(T.internacoes[T.origem.isna()].sum()), total=float(T.internacoes.sum()), matriz=float(M.internacoes.sum())); H["destino"] = H.cod6.map(c7)
    return b, M.dropna(subset=["origem", "destino"]).astype({"origem": int, "destino": int}), T.dropna(subset=["origem"]).astype({"origem": int}).set_index("origem"), Q.dropna(subset=["destino"]).astype({"destino": int}).set_index("destino"), H, ign


def _margem(b, M, T, Q, c):
    """Saídas e entradas de outro Estado, por cidade, numa complexidade (`c`): total publicado menos o que ficou dentro do Estado."""
    sai = T[c].sub(M.groupby("origem")[c].sum(), fill_value=0); ent = Q[c].sub(M.groupby("destino")[c].sum(), fill_value=0)
    assert sai.min() >= 0 and ent.min() >= 0 and abs(sai.sum() - ent.sum()) < .5, f"margens de {c} não fecham"
    return sai[sai > 0].astype(float), ent[ent > 0].astype(float)


def _ajuste(W, a, e, tol=1e-9, passos=5000):
    """Ajuste proporcional às duas margens; termina quando o maior desvio relativo da linha fica abaixo de `tol` (as colunas fecham em cada passo)."""
    for k in range(passos):
        W *= (a / W.sum(1))[:, None]; W *= e / W.sum(0)
        if k % 20 == 19 and np.abs(W.sum(1) / a - 1).max() < tol: break
    return W


def interestadual(b, M, T, Q, regic=1., km0=60., corte=.01):
    """Reparte as saídas para outros Estados entre as cidades que receberam gente de fora do Estado, em separado para média e alta complexidade.

    Peso inicial: citação na REGIC (`regic`) e proximidade (`km0`); depois ajuste proporcional às saídas e às entradas publicadas.
    Células de até `corte` internação saem e o ajuste é refeito sobre o que ficou, para as margens continuarem fechando (correção C06, achado A03).
    Fechar as margens é necessário, mas não prova que os pares sejam os reais: ver docs/auditoria/validacao_fontes_primarias.md."""
    p = b.set_index("cod_ibge"); L = ler("matriz_saude_ensino_regic2018"); L = L[L.destino > 0].assign(w=lambda t: t.saude_alta_pct + t.saude_baixa_media_pct); X = []; tot = 0.
    for c in ("media", "alta"):
        sai, ent = _margem(b, M, T, Q, c)
        if sai.empty: X.append(pd.DataFrame({"origem": pd.Series(dtype=int), "destino": pd.Series(dtype=int), c: pd.Series(dtype=float)})); continue      # ninguém saiu do Estado nesta complexidade
        K = L.pivot_table(index="origem", columns="destino", values="w", aggfunc="sum").reindex(index=sai.index, columns=ent.index).fillna(0).to_numpy() if len(L) else 0.
        o, d = p.loc[sai.index], p.loc[ent.index]; km = hav(o.lon.to_numpy()[:, None], o.lat.to_numpy()[:, None], d.lon.to_numpy()[None], d.lat.to_numpy()[None]); a, e = sai.to_numpy(), ent.to_numpy() * sai.sum() / ent.sum()
        W = (regic * K + 20 * np.exp(-km / km0) + 1e-4) * (o.uf.astype(object).to_numpy()[:, None] != d.uf.astype(object).to_numpy()[None]); W = _ajuste(W, a, e, 1e-6, 500)
        if corte:
            k = (W > corte) | (W == W.max(1, keepdims=True)) | (W == W.max(0, keepdims=True)); F = _ajuste(np.where(k, W, 0.), a, e)
            W = F if np.abs(F.sum(1) / a - 1).max() < 1e-6 else _ajuste(W, a, e)              # se o que ficou não comporta as margens, usa todas as células
        i, j = np.nonzero(W > 0); X.append(pd.DataFrame({"origem": sai.index[i], "destino": ent.index[j], c: W[i, j]})); tot += sai.sum()
    X = pd.concat(X).astype({"origem": int, "destino": int}).groupby(["origem", "destino"], as_index=False)[["media", "alta"]].sum(); X["internacoes"] = X.media + X.alta; X["gestao"] = "não separada"
    return X, float(tot), float(X.internacoes.sum())


def margens(b, M, X, T, Q):
    """Confere, por Estado e complexidade, a matriz completa contra os totais publicados na residência e na internação."""
    A = pd.concat([M, X]); uf = b.set_index("cod_ibge").uf; L = []
    for lado, R in (("origem", T), ("destino", Q)):
        for c in ("media", "alta"):
            d = (A.groupby(lado)[c].sum().reindex(R.index).fillna(0) - R[c]); g = d.groupby(uf.reindex(R.index)); L.append(pd.DataFrame(dict(lado="residência" if lado == "origem" else "internação", complexidade=c, publicado=R[c].groupby(uf.reindex(R.index)).sum(), desvio_liquido=g.sum(), desvio_absoluto=g.apply(lambda v: v.abs().sum()), maior_desvio_municipal=g.apply(lambda v: v.abs().max()))).rename_axis("uf").reset_index())
    return pd.concat(L, ignore_index=True)


def municipios(b, M, X, T, H, cm):
    p = b.set_index("cod_ibge"); A = pd.concat([M, X]); A["fora"] = A.origem != A.destino; A["v"] = A.media * cm[0] + A.alta * cm[1]; d = p[["municipio", "uf", "pop_censo2022", "pop2025"]].copy(); d["faixa4"] = fx(b).values
    d["internacoes_residentes"] = T.internacoes; d["na_propria_cidade"] = M[M.origem == M.destino].groupby("origem").internacoes.sum(); d["alta_residentes"] = T.alta; d["alta_na_propria"] = M[M.origem == M.destino].groupby("origem").alta.sum()
    d[["na_propria_cidade", "alta_na_propria"]] = d[["na_propria_cidade", "alta_na_propria"]].fillna(0); d["pct_fora"] = 100 * (1 - d.na_propria_cidade / d.internacoes_residentes); d["pct_fora_alta"] = 100 * (1 - d.alta_na_propria / d.alta_residentes.where(d.alta_residentes > 0)); d["outro_estado"] = X.groupby("origem").internacoes.sum(); d["outro_estado"] = d.outro_estado.fillna(0)
    e = A[A.fora].groupby("destino"); d["recebe_de_fora"] = e.internacoes.sum(); d["recebe_alta_de_fora"] = e.alta.sum(); d["origens"] = M[(M.origem != M.destino) & (M.internacoes >= MIN)].groupby("destino").origem.nunique(); tot = A.groupby("destino").internacoes.sum(); d["internacoes_na_cidade"] = tot
    k = ["recebe_de_fora", "recebe_alta_de_fora", "origens", "internacoes_na_cidade"]; d[k] = d[k].fillna(0); d["pct_de_fora"] = 100 * d.recebe_de_fora / d.internacoes_na_cidade.where(d.internacoes_na_cidade > 0); d["saldo"] = d.recebe_de_fora - (d.internacoes_residentes - d.na_propria_cidade)
    f = A[A.fora].groupby(["origem", "destino"], as_index=False).internacoes.sum().sort_values("internacoes", ascending=False); t = f.drop_duplicates("origem").set_index("origem"); d["principal_destino"] = t.destino.map(p.municipio + "/" + p.uf); d["cod_principal"] = t.destino; d["pct_principal"] = 100 * t.internacoes / f.groupby("origem").internacoes.sum()
    z = p.reindex(t.destino); d["km_principal"] = pd.Series(hav(p.lon.reindex(t.index).to_numpy(), p.lat.reindex(t.index).to_numpy(), z.lon.to_numpy(), z.lat.to_numpy()), index=t.index); d["principal_para"] = t.groupby("destino").size(); d["principal_para"] = d.principal_para.fillna(0)
    km = hav(p.lon.reindex(f.origem).to_numpy(), p.lat.reindex(f.origem).to_numpy(), p.lon.reindex(f.destino).to_numpy(), p.lat.reindex(f.destino).to_numpy()); d["km_medio_fora"] = (f.internacoes * km).groupby(f.origem.values).sum() / f.groupby("origem").internacoes.sum()
    d["tem_hospital_sus"] = d.index.isin(H.destino[H.intern > 0]); s = d.pct_fora / 100; d["papel_internacoes"] = np.select([(d.recebe_de_fora >= POLO_N) & (d.pct_de_fora >= 100 * POLO_S), s >= DEP, s >= .5], ["polo", "dependente", "parcialmente dependente"], "atende a maior parte em casa"); return d.reset_index()


def gestor(b, M, H):
    """Onde se internam os de fora: por dono do hospital e por gestor do contrato (só dentro do Estado)."""
    f = M[M.origem != M.destino]; g = f.groupby("gestao").internacoes.sum(); a = M.groupby("gestao").internacoes.sum(); e = H.groupby("esfera").intern.sum()
    return pd.concat([pd.DataFrame({"corte": "gestor do contrato", "grupo": g.index, "pct_dos_de_fora": 100 * g.values / g.sum(), "pct_de_todas": 100 * a.reindex(g.index).values / a.sum()}), pd.DataFrame({"corte": "dono do hospital", "grupo": e.index, "pct_dos_de_fora": np.nan, "pct_de_todas": 100 * e.values / e.sum()})])


def custos(b, M, X, T, cm):
    z = b[b.gasto.notna()].set_index("cod_ibge"); pop = z.pop2025; H = z.hosp * pop; liq = (z.hosp - z.sus_especializada - z.sus_estado - z.de_municipios).clip(lower=0) * pop; val = lambda t: t.media * cm[0] + t.alta * cm[1]; tot = z.gasto * pop; R, L = {"gasto": z.gasto}, []
    mun = M[M.gestao == "municipal"]; com = set(mun.destino); prop = pd.concat([mun, M[~M.destino.isin(com)]]); X = X.copy()               # onde há contrato municipal, usa só os hospitais dele
    ju = lambda A: A.assign(w=val(A)); V = {"principal": (pd.concat([prop, X]), None), "todos os hospitais": (pd.concat([M, X]), None), "por número de internações": (pd.concat([prop, X]), 1), "sem outros Estados": (prop, None)}; S = {}
    for n, (A, un) in V.items():
        A = A.assign(w=A.internacoes) if un else ju(A); fl = A[A.origem != A.destino].groupby(["origem", "destino"], as_index=False).w.sum(); fica = A[A.origem == A.destino].groupby("origem").w.sum()
        for q, D in (("bruto", H), ("líquido", liq)):
            s, nr, rec, per = realocar(D, fl, fica); R[f"internações reais, {q}, {n}"] = (tot - nr + rec) / pop; S[q, n] = (s, nr, rec); L.append(dict(cenario=n, conta=q, realocada_bi=nr.sum() / 1e9, sem_origem_bi=per / 1e9, diferenca_soma_bi=((tot - nr + rec).sum() - tot.sum() + per) / 1e9))
    s, nr, rec = S["bruto", "principal"]; nl, rl = S["líquido", "principal"][1:]; old = ler("custo_ajustado_municipios").set_index("cod_ibge"); esc = old["ajustado: educação básica"] - old.gasto; urb = old["ajustado: serviços urbanos (trabalhadores de fora, 1/3 do dia)"] - old.gasto
    R["tudo junto, internações reais"] = R["internações reais, bruto, principal"] + esc.reindex(z.index) + urb.reindex(z.index); mu = pd.DataFrame({"parcela_nao_residentes": s, "hosp_municipal_mi": H / 1e6, "bruto_de_fora_mi": nr / 1e6, "bruto_usado_fora_mi": rec / 1e6, "liquido_de_fora_mi": nl / 1e6, "liquido_usado_fora_mi": rl / 1e6})
    return pd.DataFrame(R).reset_index(), pd.DataFrame(L), mu.reset_index()


def confronto(b, m):
    """O que a estimativa da primeira versão (REGIC + suposição) acertou e errou."""
    from .fase4_analises import fracao_fora
    d = m.set_index("cod_ibge"); g = ler("dependencia_saude").set_index("cod_ibge"); f, gr = fracao_fora(b, None, .293); L = ler("matriz_saude_ensino_regic2018"); bm = L[(L.destino > 0) & (L.saude_alta_pct > 0)].sort_values(["saude_alta_pct", "distancia_km"], ascending=[False, True]).drop_duplicates("origem").set_index("origem").destino
    b2 = L[(L.destino > 0) & (L.saude_baixa_media_pct > 0)].sort_values(["saude_baixa_media_pct", "distancia_km"], ascending=[False, True]).drop_duplicates("origem").set_index("origem").destino; k = d.index.intersection(bm.index); w = d.internacoes_residentes; R = []
    R += [("% das cidades em que o destino da alta complexidade na REGIC é o principal destino real das internações", 100 * float((d.cod_principal.reindex(k) == bm.reindex(k)).mean())), ("% das cidades em que o destino de baixa e média complexidade na REGIC é o principal destino real", 100 * float((d.cod_principal.reindex(b2.index) == b2).mean()))]
    for i, n in enumerate(("sem parto hospitalar pelo SUS", "com parto, mas envia internações", "com parto e não envia")): q = gr[gr == i].index; R += [(f"% internado fora, suposto: {n}", 100 * float(np.average(f[q], weights=w.reindex(q).fillna(0)))), (f"% internado fora, real: {n}", float(np.average(d.pct_fora.reindex(q).fillna(0), weights=w.reindex(q).fillna(0))))]
    kk = g.papel_saude.eq("polo regional"); R += [("polos na REGIC", float(kk.sum())), ("polos nas internações reais", float(d.papel_internacoes.eq("polo").sum())), ("polos nas duas", float((d.papel_internacoes.eq("polo") & kk.reindex(d.index)).sum()))]
    return pd.DataFrame(R, columns=["medida", "valor"])


def por_faixa(b, m, cu, H):
    d = m.merge(cu, on="cod_ibge", how="left").merge(b[["cod_ibge", "hosp"]], on="cod_ibge"); L = []
    for f in FXN + ["Brasil"]:
        g = d if f == "Brasil" else d[d.faixa4 == f]; r = g.internacoes_residentes.sum(); L.append(dict(faixa=f, municipios=len(g), com_hospital=int(g.tem_hospital_sus.sum()), pct_fora=100 * (1 - g.na_propria_cidade.sum() / r), pct_fora_alta=100 * (1 - g.alta_na_propria.sum() / g.alta_residentes.sum()), pct_outro_estado=100 * g.outro_estado.sum() / r, km_mediana=g.km_principal.median(), pct_de_fora=100 * g.recebe_de_fora.sum() / g.internacoes_na_cidade.sum(), internacoes_mil_hab=1000 * r / g.pop2025.sum(),
                 polos=int((g.papel_internacoes == "polo").sum()), dependentes=int((g.papel_internacoes == "dependente").sum()), bruto_de_fora_bi=g.bruto_de_fora_mi.sum() / 1e3, bruto_usado_fora_bi=g.bruto_usado_fora_mi.sum() / 1e3, saldo_por_hab=1e6 * (g.bruto_usado_fora_mi.sum() - g.bruto_de_fora_mi.sum()) / g.pop2025.sum()))
    return pd.DataFrame(L)


def polos_gasto(b, m):
    a = amostra3(pd.read_parquet(config.PROCESSED / "fase3" / "base_analise_fase3.parquet")).merge(b[["cod_ibge", "hosp", "sus_especializada", "sus_estado"]], on="cod_ibge").merge(m[["cod_ibge", "papel_internacoes", "recebe_de_fora"]], on="cod_ibge"); a["rep"] = a.sus_especializada + a.sus_estado; a["polo"] = (a.papel_internacoes == "polo").astype(float); L = []
    a["por_mil"] = 1000 * a.recebe_de_fora / a.pop2025
    for n, y in (("Hospitais e ambulatórios", a.hosp), ("Repasses do SUS para especializada e do Estado", a.rep), ("Saúde sem esses repasses", a.g_saude - a.rep), ("Educação (comparação)", a.g_educ)):
        for v in ("polo", "por_mil"): X = desenho(a, [v] + AMB, True, fx=True); r = ols(y, X, a.reg_intermediaria); ci = r.conf_int().loc[v]; L.append(dict(medida=n, variavel=v, dif=r.params[v], ic_inf=ci[0], ic_sup=ci[1], polos=int(a.polo.sum()), municipios=len(a)))
    return pd.DataFrame(L)


def papel_regional(b, m):
    """Exportadoras e importadoras de serviços com as internações reais no lugar da REGIC. Trabalho e ensino superior seguem o Censo 2010."""
    s = ler("saldos_servicos").merge(m[["cod_ibge", "recebe_de_fora", "saldo", "pct_fora"]], on="cod_ibge"); s["papel_internacao"] = np.select([(s.recebe_de_fora >= POLO_N) & (s.saldo > 0), s.pct_fora >= 50], ["recebe", "envia"], "equilibrada"); k = ["papel_trabalho", "papel_ensino_superior", "papel_internacao"]; r, e = (s[k] == "recebe").sum(axis=1), (s[k] == "envia").sum(axis=1)
    s["papel_regional"] = np.select([(r >= 2) & (e == 0), (e >= 2) & (r == 0)], ["presta serviços à região", "depende da região"], "situação mista"); return s[["cod_ibge", "municipio", "uf", "faixa4"] + k + ["papel_regional"]]


def apac(b):
    a = pd.read_parquet(RAWD / "sia_apac_2024.parquet"); c7 = dict(zip(b.cod_ibge // 10, b.cod_ibge)); a["cod_ibge"] = a.cod6.map(c7); a = a.dropna(subset=["cod_ibge"]).astype({"cod_ibge": int}).groupby(["cod_ibge", "lado"])[["oncologia", "nefrologia", "total"]].sum().unstack("lado").reindex(b.cod_ibge).fillna(0); a.columns = [f"{x}_{y}" for x, y in a.columns]
    r = a.reset_index().merge(b[["cod_ibge", "municipio", "uf", "pop2025"]], on="cod_ibge"); r["faixa4"] = fx(b).values; L = []
    for k in ("oncologia", "nefrologia", "total"):
        q, u = r[f"{k}_atendimento"], r[f"{k}_residencia"]; o = q.sort_values(ascending=False); c = o.cumsum() / o.sum(); L.append(dict(servico=k, valor_bi=q.sum() / 1e9, cidades_que_atendem=int((q > 0).sum()), cidades_para_50pct=int((c < .5).sum() + 1), saida_minima_pct=100 * (u - q).clip(lower=0).sum() / u.sum(), residentes_em_cidade_sem_servico_pct=100 * u[q == 0].sum() / u.sum()))
    return r, pd.DataFrame(L)


def rodar():
    b, M, T, Q, H, ign = dados(); v = pd.read_parquet(RAWD / "sih_valor_medio_2024.parquet").set_index("Complexidade"); cm = (v["Valor total"] / v["Internações"])[["Média complexidade", "Alta complexidade"]].to_numpy(); X, sai, ent = interestadual(b, M, T, Q); mg = margens(b, M, X, T, Q); assert mg.maior_desvio_municipal.max() < .01, "a matriz não reproduz os totais publicados"; salvar(mg, "sih_margens"); m = municipios(b, M, X, T, H, cm); R, C, cu = custos(b, M, X, T, cm)
    nome = b.set_index("cod_ibge"); nome = nome.municipio + "/" + nome.uf; P = M.groupby(["origem", "destino"], as_index=False)[["internacoes", "media", "alta"]].sum(); P["destino_pub"] = np.where((P.internacoes < MIN) & (P.origem != P.destino), 0, P.destino); P = P.groupby(["origem", "destino_pub"], as_index=False)[["internacoes", "media", "alta"]].sum().rename(columns={"destino_pub": "destino"})
    fe = T.internacoes.sub(M.groupby("origem").internacoes.sum(), fill_value=0).clip(lower=0); P = pd.concat([P, pd.DataFrame({"origem": fe.index, "destino": -1, "internacoes": fe.values})[fe.values > 0]]); P.loc[(P.alta < MIN) & (P.destino > 0) & (P.origem != P.destino), ["media", "alta"]] = np.nan
    P.insert(1, "nome_origem", P.origem.map(nome)); P.insert(3, "nome_destino", P.destino.map({**nome.to_dict(), 0: "Outras cidades do Estado (fluxos com menos de 5 internações)", -1: "Outro Estado"})); salvar(P, "sih_matriz_internacoes_2024"); salvar(m, "sih_municipios"); salvar(cu, "sih_custo_nao_residentes"); salvar(C, "sih_conferencia_realocacao"); salvar(R, "sih_custo_ajustado_municipios")
    salvar(custo_porte(R), "sih_custo_porte"); salvar(por_faixa(b, m, cu, H), "sih_faixas"); salvar(gestor(b, M, H), "sih_gestor"); salvar(papel_regional(b, m), "sih_papel_regional"); h = H.merge(m[["cod_ibge", "papel_internacoes"]], left_on="destino", right_on="cod_ibge"); mh = h.esfera.eq("Administração Pública Municipal"); po = h.papel_internacoes.eq("polo"); salvar(confronto(b, m), "sih_confronto_estimativa"); salvar(polos_gasto(b, m), "sih_polos_gasto"); a, k = apac(b); salvar(a, "apac_municipios"); salvar(k, "apac_resumo")
    f = P[(P.destino > 0) & (P.origem != P.destino)]; o = m.recebe_de_fora.sort_values(ascending=False); c = o.cumsum() / o.sum(); l = pd.read_parquet(RAWD / "cnes_leitos_sus_dez2024.parquet"); ls = l.drop(columns=["cod6", "Total"]).sum()
    salvar(pd.DataFrame([("internações publicadas para residentes de cidades brasileiras", ign["total"]), ("residência ignorada", ign["residencia_ignorada"]), ("internações na matriz dentro do Estado", ign["matriz"]), ("saídas para outro Estado", sai), ("entradas de outro Estado", ent), ("% internado fora da cidade", 100 * (1 - m.na_propria_cidade.sum() / m.internacoes_residentes.sum())), ("% internado fora, alta complexidade", 100 * (1 - m.alta_na_propria.sum() / m.alta_residentes.sum())),
                          ("cidades com hospital do SUS", m.tem_hospital_sus.sum()), ("cidades para metade das internações de fora", (c < .5).sum() + 1), ("% das internações dos polos em hospitais da administração municipal", 100 * h.intern[mh & po].sum() / h.intern[po].sum()), ("% das internações das demais cidades em hospitais da administração municipal", 100 * h.intern[mh & ~po].sum() / h.intern[~po].sum()), ("valor médio, média complexidade", cm[0]), ("valor médio, alta complexidade", cm[1])] + [(f"leitos do SUS: {k}", x) for k, x in ls.items()], columns=["medida", "valor"]), "sih_conferencia")
