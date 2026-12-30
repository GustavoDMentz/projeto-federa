"""Fase VII, reapresentação das fusões e das perdas (correções C04, C05, C14, C16 e C17; achados A11, A12, A13, N2, N4, N5 e N6).

São CENÁRIOS CONDICIONAIS. Cada linha diz o que foi suposto; nenhuma é previsão nem efeito medido de uma fusão."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import fase7_dados as D, fase7_estruturas as E

CEN, A_, B_ = "Todas até 5 mil hab.", "até 30,6 mil", "acima de 30,6 mil"; SERV = ["saude", "educ", "outras"]; ANOS = np.arange(1, 21); TAXAS = (.03, .05, .08); MANDATO = 4
# Lima e Leite (2021), Tabela 4: efeito, em log, de uma área virar município, sobre o gasto por habitante. Todas as linhas publicadas, com ou sem significância. FPM: Tabela 6.
LIMA_LEITE = [("Despesa total", .050, .023), ("Administração e planejamento", .074, .031), ("Legislativo", .111, .032), ("Transporte", .185, .015), ("Saúde e saneamento", .076, .035), ("Habitação e urbanismo", .085, .010), ("Educação", .011, .026), ("Assistência e previdência", .037, .041), ("FPM por habitante", .120, .020)]


def _grupos(d):
    x = d.assign(g=d.cod_ibge.map(D.ler("fusao_municipios").set_index("cod_ibge").ate5mil_cod_sede)); x = x[x.groupby("g").cod_ibge.transform("size") > 1].copy(); assert x[[f + "_m" for f in E.F]].notna().all().all(); return x


def trajetoria(d, V, N=2000):
    """Economia de administração e Câmara, ano a ano, em cada sorteio; e a transição. Mesmas suposições da Fase VII."""
    x = _grupos(d); U, S = E.sorteios(V, N); G, sd = pd.factorize(x.g); P = x.pop2025.values.astype(float); PT = np.bincount(G, P); ab = (x.cod_ibge != x.g).values; pes = np.average(x.pct_pessoal.fillna(x.pct_pessoal.median()), weights=x.desp_m); A, C = x.adm_m.values, x.leg_m.values; AG = np.bincount(G, A)
    pa, pl = E.economia(G, P, A, S[("adm", A_, True)], S[("adm", B_, True)]), E.economia(G, P, C, S[("leg", A_, True)], S[("leg", B_, True)]); Ps, Cs = np.bincount(G, P * ~ab), np.bincount(G, C * ~ab); pot = np.maximum(np.bincount(G, C * ab) - (E.cadeiras(PT) - E.cadeiras(Ps)) * Cs / E.cadeiras(Ps), 0)
    adm = np.stack([E.no_tempo(AG[None], pa, pes, h, U).sum(1) for h in ANOS], 1); cam = (pl + U["camara"][:, None] * (pot[None] - pl)).sum(1); return x, adm / 1e9, cam / 1e9, U["transicao"] * (A * ab).sum() / 1e9


def metricas(d, V, tr):
    """As contas que não podem ser confundidas, lado a lado."""
    x, adm, cam, tra = tr; z = D.ler("fusao_resumo").set_index("cenario").loc[CEN]; gasto = x.desp_m.sum() / 1e9; q = lambda v: (np.median(v), np.quantile(v, .05), np.quantile(v, .95)); s = z.servicos_pela_curva_com_receita_bi; r = adm[:, 9] + cam
    L = [("Economia contábil teórica", "Se o grupo gastasse, por habitante, como uma cidade do tamanho somado; ignora que a receita também se soma", z.contabil_central, z.contabil_ic_inf, z.contabil_ic_sup, "por ano"), ("Economia condicionada à receita", "Mesma curva, com população e receita somadas; inclui serviços, que custariam mais", z.mesma_receita_central, z.mesma_receita_ic_inf, z.mesma_receita_ic_sup, "por ano"),
         ("Realizável no 10º ano, serviços fixos", "Só administração e Câmara; supõe que saúde, educação e demais áreas não mudam de custo", *q(r), "por ano"), ("Realizável no 10º ano, serviços pela curva com receita", "O anterior, menos o custo extra que a curva indica para os serviços", *q(r + s), "por ano"),
         ("  parte da administração", "Saídas de pessoal de 2% a 5% ao ano, sem reposição", *q(adm[:, 9]), "por ano"), ("  parte da Câmara", "Da curva com receita à soma das Câmaras extintas", *q(cam), "por ano"), ("Custo de transição", "5% a 20% do gasto administrativo das absorvidas", *q(tra), "uma vez"), ("FPM que vai para outras cidades", "Regra legal pura; é redistribuição, não economia", z.fpm_perdido_bi, np.nan, np.nan, "por ano")]
    return pd.DataFrame(L, columns=["medida", "suposicao", "central", "faixa90_inf", "faixa90_sup", "periodicidade"]).assign(pct_do_gasto_das_envolvidas=lambda t: 100 * t.central / gasto)


def valor_presente(d, V, tr):
    """Soma de 20 anos trazida a hoje, com três reações dos serviços e três taxas; Câmara desde o 1º ano ou só depois de um mandato."""
    x, adm, cam, tra = tr; S = sum(x[f + "_m"].sum() for f in SERV) / 1e9; sv = -D.ler("fusao_resumo").set_index("cenario").loc[CEN].servicos_pela_curva_com_receita_bi; L = []
    for cn, ini in (("Câmara desde o 1º ano", 1), (f"Câmara depois de {MANDATO} anos", MANDATO + 1)):
        F = adm + cam[:, None] * (ANOS >= ini)
        for n, c in (("não mudam", 0.), ("seguem a curva com receita", sv), ("+1%", .01 * S), ("+2%", .02 * S), ("+3%", .03 * S), ("+5%", .05 * S)):
            o = dict(camara=cn, servicos=n, custo_anual_dos_servicos_bi=c, saldo_no_10o_ano_bi=np.median(F[:, 9]) - c)
            for t in TAXAS: v = ((F - c) / (1 + t) ** ANOS).sum(1) - tra; o |= {f"valor_presente_{round(100 * t)}pct_bi": np.median(v), f"sorteios_negativos_{round(100 * t)}pct": 100 * (v < 0).mean()}
            L.append(o)
    return pd.DataFrame(L)


def limiares(d, V, tr):
    """Quanto os serviços das fundidas teriam de encarecer para a economia sumir. São duas perguntas: num ano (o 10º) ou na soma de 20 anos."""
    x, adm, cam, tra = tr; S = sum(x[f + "_m"].sum() for f in SERV) / 1e9; L = [dict(metrica="Saldo do 10º ano", taxa=np.nan, camara="qualquer", limiar_pct=100 * np.median(adm[:, 9] + cam) / S)]
    for cn, ini in (("desde o 1º ano", 1), (f"depois de {MANDATO} anos", MANDATO + 1)):
        for t in TAXAS: f = (1 + t) ** -ANOS.astype(float); L.append(dict(metrica="Valor presente de 20 anos", taxa=t, camara=cn, limiar_pct=100 * np.median(((adm + cam[:, None] * (ANOS >= ini)) * f).sum(1) - tra) / (S * f.sum())))
    return pd.DataFrame(L).assign(gasto_com_servicos_bi=S)


def servicos(d, tr):
    """Extremos aritméticos para cobertura e qualidade: igualar o gasto por morador em saúde e educação dentro de cada grupo. Não são previsões."""
    x = tr[0]; P = x.pop2025; v = (x.saude_m + x.educ_m) / P; g = v.groupby(x.g); sede = x.g.map(dict(zip(x.cod_ibge, v))); return pd.DataFrame([dict(hipotese="Todos passam ao maior gasto por morador do grupo", mudanca_bi=((g.transform("max") - v) * P).sum() / 1e9), dict(hipotese="Todos passam ao gasto por morador da sede", mudanca_bi=((sede - v) * P).sum() / 1e9), dict(hipotese="Todos passam ao menor gasto por morador do grupo", mudanca_bi=((g.transform("min") - v) * P).sum() / 1e9)])


def incerteza_conjunta(d, B=200):
    """Reestima as cinco áreas juntas, sorteando Estados inteiros, para manter a ligação entre elas (a versão auditada sorteava cada área à parte)."""
    x = _grupos(d); G, _ = pd.factorize(x.g); P = x.pop2025.values.astype(float); r = np.random.default_rng(E.SEM); u = d.uf.unique(); ix = d.groupby("uf").indices; o = []
    q0 = d.assign(lpop=np.log(d.pop2025), lrec=np.log(d.rec_m), lrenda=np.log(d.renda_dom_pc_media_2022), ldens=np.log(d.densidade_hab_km2)); c0 = ["lpop", "lrenda", "urb22", "ldens", "idosos22"]
    for _ in range(B):
        s = r.choice(u, len(u)); q = q0.iloc[np.concatenate([ix[c] for c in s])]; gr = np.repeat(np.arange(len(s)), [len(ix[c]) for c in s]); D_ = np.eye(len(s))[gr]; l = {}
        for f in E.F:
            y = np.log(q[f + "_m"].where(q[f + "_m"] > 0)).values
            for rc in (False, True):
                e = []
                for m in (q.pop2025 <= E.CORTE, (q.pop2025 > E.CORTE) & ~q.capital):
                    X = np.column_stack([q[(["lpop", "lrec"] if rc else ["lpop"]) + c0[1:]].astype(float), D_]); k = m.values & np.isfinite(y) & np.isfinite(X).all(1); e.append(np.linalg.lstsq(X[k], y[k], rcond=None)[0][:1 + rc].sum())
                l[f, rc] = E.economia(G, P, x[f + "_m"].values, *e).sum() / 1e9
        o.append([sum(l[f, False] for f in E.F), sum(l[f, True] for f in E.F), l["leg", True] + l["adm", True], sum(l[f, True] for f in SERV)])
    o = np.array(o); return pd.DataFrame(dict(medida=["Contábil teórica", "Condicionada à receita", "  administração e Câmara", "  serviços"], mediana=np.median(o, 0), faixa90_inf=np.quantile(o, .05, 0), faixa90_sup=np.quantile(o, .95, 0)))


def emancipacoes(d, tr):
    """O estudo de emancipações inteiro. O inverso aritmético é só ordem de grandeza: desfazer uma cidade não é o contrário de criá-la."""
    x = tr[0]; g = {"Despesa total": x.desp_m.sum(), "Administração e planejamento": x.adm_m.sum(), "Legislativo": x.leg_m.sum()}
    return pd.DataFrame([dict(area=a, efeito_da_emancipacao_pct=100 * b, erro_padrao_pct=100 * e, significativo_a_5pct=abs(b / e) > 1.96, inverso_aritmetico_bi=(g[a] * b / (1 + b) / 1e9 if a in g else np.nan)) for a, b, e in LIMA_LEITE])


def unidades():
    """Uma linha por unidade fundida e regra. Somar a economia por município (fusao_municipios) contaria a mesma unidade várias vezes."""
    m = D.ler("fusao_municipios"); L = []
    for k, n in (("pec188", "PEC 188"), ("ate5mil", "Todas até 5 mil hab."), ("ate10mil", "Todas até 10 mil hab."), ("ate20mil", "Todas até 20 mil hab.")):
        q = m[m[k + "_papel"] != "sem mudança"]; g = q.groupby(k + "_cod_sede"); L.append(pd.DataFrame(dict(sede=g[k + "_sede"].first(), uf=g.uf.first(), municipios=g.size(), populacao=g.pop2025.sum(), fpm_antes=g[k + "_fpm_da_unidade_antes"].first(), fpm_depois=g[k + "_fpm_da_unidade_depois"].first(), economia_realizavel_ano10=g[k + "_economia_realizavel_ano10_da_unidade"].first())).rename_axis("cod_sede").reset_index().assign(regra=n))
    t = pd.concat(L, ignore_index=True); assert not t.duplicated(["regra", "cod_sede"]).any(); return t


def perdas_por_denominador(d):
    """Quantas cidades perderiam mais de 20% da receita, em cada regra, conforme a receita usada na conta."""
    m = D.ler("fpm_municipios").set_index("cod_ibge").reindex(d.cod_ibge); at = d.fpm_atual.values; ded = d.fpm_deducao_fundeb.where(d.fpm_deducao_fundeb.between(.05 * d.fpm_atual, .5 * d.fpm_atual)); R = {"receita_bruta": d.rec_corrente_bruta_r.values, "receita_menos_retencao_do_fpm": (d.rec_corrente_bruta_r - ded.fillna(ded.sum() / d.fpm_atual[ded.notna()].sum() * d.fpm_atual)).values, "receita_media_2019_2025": d.rec_m.values}
    return pd.DataFrame([dict(cenario=c[4:], **{k: int(((m[c].values - at) / v < -.2).sum()) for k, v in R.items()}) for c in m.columns if c.startswith("fpm_P")])


def rodar(d):
    _, V = E.elasticidades(d); tr = trajetoria(d, V)
    for n, t in (("fusao_metricas", metricas(d, V, tr)), ("fusao_valor_presente", valor_presente(d, V, tr)), ("fusao_limiares", limiares(d, V, tr)), ("fusao_servicos_extremos", servicos(d, tr)), ("fusao_incerteza_conjunta", incerteza_conjunta(d)), ("fusao_emancipacoes", emancipacoes(d, tr)), ("fusao_unidades", unidades()), ("fpm_perdas_por_denominador", perdas_por_denominador(d))): D.salvar(t, n)
