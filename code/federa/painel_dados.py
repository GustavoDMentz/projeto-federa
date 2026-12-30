"""Dados do painel interativo: só lê as tabelas das Fases I a VII e o contorno do IBGE; não recalcula nenhum resultado.

municipios(): uma lista por município (5.571), na ordem de CAMPOS. Valor ausente na fonte continua ausente (null).
mapa():       contornos do IBGE guardados como trechos de fronteira compartilhados entre vizinhos, para não abrir frestas.
textos():     hipóteses, cuidados e resumos por ranking, por cenário e do estudo."""
from __future__ import annotations
import json, re
import numpy as np
import pandas as pd
from . import config, fpm

P = config.PROCESSED
ler = lambda fase, nome: pd.read_parquet(P / f"fase{fase}" / f"{nome}.parquet")
MALHA = config.RAW / "ibge" / "malha" / "municipios_qualidade_minima.geojson"
FAIXAS = ["quinto superior, com segurança", "acima do meio", "sem posição definida", "abaixo do meio", "quinto inferior, com segurança"]
PORTES = ["até 5 mil", "5 a 10,2 mil", "10,2 a 20 mil", "20 a 50 mil", "50 a 100 mil", "100 a 500 mil", "mais de 500 mil"]                                            # Fase V, Censo 2022
FAIXAS_FPM = ["até 5 mil", "5 a 10,2 mil", "10,2 a 17 mil", "17 a 30,6 mil", "30,6 a 50,9 mil", "50,9 a 101,9 mil", "101,9 a 156,2 mil", "156,2 a 500 mil", "mais de 500 mil"]  # Fases II e VII, população de 2025
COMPONENTES = ["Nutrição e Cuidados Médicos Básicos", "Água e Saneamento", "Moradia", "Segurança Pessoal", "Acesso ao Conhecimento Básico", "Acesso à Informação e Comunicação",
               "Saúde e Bem-estar", "Qualidade do Meio Ambiente", "Direitos Individuais", "Liberdades Individuais e de Escolha", "Inclusão Social", "Acesso à Educação Superior"]
CENARIOS = {"P1": "P1_por_habitante", "P1b": "P1b_mantem_capitais", "P1c": "P1c_no_estado", "P2": "P2_necessidades", "P2b": "P2b_com_escala", "P2c": "P2c_meia_escala", "P2d": "P2d_menos_capacidade",
            "P3a": "P3_faixas_novas", "P3b": "P3_teto4", "P3c": "P3_teto2", "P3d": "P3_metade"}                       # Fase VII
CENARIOS2 = {"S1": "S1_regra_sem_protecao", "S2": "S2_sem_degraus", "S3": "S3_cota_nacional"}                         # Fase II, mesmo total e mesmo FPM de partida


def faixa_de(inf, sup, n):
    """Mesma regra da Fase V: a faixa sai do intervalo de 95%, não da posição."""
    return np.select([sup <= .2 * n, sup <= .5 * n, inf > .8 * n, inf > .5 * n], [0, 1, 4, 3], 2)


def tabela() -> pd.DataFrame:
    q = ler(5, "quadro_municipios").set_index("cod_ibge"); I = q.index; d = {}
    a, s, f, c2, par, b7 = (ler(k, n).set_index("cod_ibge") for k, n in ((3, "base_analise_fase3"), (4, "sih_municipios"), (7, "fpm_municipios"), (2, "cenarios_municipios"), (5, "cidades_parecidas"), (7, "base_fase7")))
    ips = pd.read_parquet(config.PROCESSED / "base_municipal_consolidada.parquet"); ips = ips.set_index(ips.cod_ibge.astype(int))
    r = lambda x, k=0: x.reindex(I).astype(float).round(k)
    d["nome"], d["uf"] = q.municipio, q.uf
    d["pop"], d["pop25"] = r(q.pop_censo2022), r(b7.pop2025).fillna(r(a.pop2025))
    d["porte"] = q.porte.map(PORTES.index, na_action="ignore"); d["faixa_fpm"] = f.faixa.astype(str).map(FAIXAS_FPM.index).reindex(I)
    d["capital"] = b7.capital.astype(float).reindex(I)
    # progresso social
    d["ips"] = r(q.ips, 2)
    for k, c in (("nhb", "Necessidades Humanas Básicas"), ("fbe", "Fundamentos do Bem-estar"), ("opo", "Oportunidades")): d[k] = r(ips["ips26__" + c], 2)
    for i, c in enumerate(COMPONENTES): d[f"c{i}"] = r(ips["ips26__" + c], 2)
    # dinheiro, em reais de 2025
    d["fpm"], d["rec25"] = r(f.fpm_A_atual), r(f.rec_corrente_bruta_r); d["fpm_hab"] = (f.fpm_A_atual / f.pop2025).reindex(I).round(0)
    d["capac"], d["trib"], d["anos"] = r(q.capacidade), r(q.tributos), q.anos_de_contas
    for k, c in (("rec", "rec_corrente_bruta"), ("gasto", "desp_total_exceto_intra_liq"), ("admleg", "admleg"), ("saude", "desp_f10_saude_liq"), ("educ", "desp_f12_educacao_liq"), ("invest", "desp_investimentos_liq")): d[k] = r(a[c + "_pc_m"])
    d["dep_transf"], d["dep_fpm"] = r(100 * a.dep_transf, 1), r(100 * a.dep_fpm, 1)
    # condições sociais
    d["pobreza"], d["renda"], d["urb"], d["idosos"], d["pib"] = r(100 * a.pobreza22, 1), r(a.renda_dom_pc_media_2022), r(100 * a.urb22, 1), r(100 * a.idosos22, 1), r(a.pib_pc_m)
    # serviços na região, internações de 2024
    d["int_fora"], d["int_de_fora"], d["destino"] = r(s.pct_fora, 1), r(s.pct_de_fora, 1), s.principal_destino.reindex(I)
    # rankings: posição, intervalo de 95% e faixa; país e Estado
    for i in range(1, 6):
        x = ler(5, f"ranking_{i}_nacional").set_index("cod_ibge").reindex(I); e = ler(5, f"ranking_{i}_estadual").set_index("cod_ibge").reindex(I)
        d[f"r{i}"], d[f"r{i}i"], d[f"r{i}s"], d[f"r{i}f"] = x.posicao, x.pos_inf, x.pos_sup, x.faixa_posicao.map(FAIXAS.index, na_action="ignore")
        d[f"r{i}u"], d[f"r{i}ui"], d[f"r{i}us"], d[f"r{i}uf"] = e.pos_uf, e.pos_uf_inf, e.pos_uf_sup, e.faixa_posicao_uf.map(FAIXAS.index, na_action="ignore")
        if i == 1: d["r1x"] = x.posicao_sem_sobreposicao
        if i == 3:
            d["r6"], d["r6i"], d["r6s"] = x.posicao_com_condicoes, x.pos_inf_com_condicoes, x.pos_sup_com_condicoes
            n = d["r6"].notna().sum(); d["r6f"] = pd.Series(faixa_de(d["r6i"], d["r6s"], n), I, dtype=float).where(d["r6"].notna())
    # regras do FPM: valor que a cidade receberia, em reais; o de hoje está em "fpm"
    for k, c in CENARIOS.items(): d[k] = r(f["fpm_" + c])
    for k, c in CENARIOS2.items(): d[k] = r(c2[c])
    d["sorteios"] = r(f.ganha_pct_sorteios_com_escala, 1)
    # comparação com as 15 cidades mais parecidas
    d["par_dif"], d["par_inf"], d["par_sup"], d["par_fraca"] = r(par.diferenca, 1), r(par.ic_inf, 1), r(par.ic_sup, 1), par.comparacao_fraca.astype(float).reindex(I)
    cod = {f"{m}/{u}": c for c, m, u in zip(q.index, q.municipio, q.uf)}
    d["parecidas"] = par.parecidas.reindex(I).map(lambda t: [cod[n] for n in t.split("; ")] if isinstance(t, str) else None)
    return pd.DataFrame(d, index=I).sort_values(["uf", "nome"]).reset_index()


def _v(x):
    if isinstance(x, (list, str)): return x
    if x is None or pd.isna(x): return None
    return int(x) if float(x).is_integer() else float(x)


def municipios(d: pd.DataFrame) -> str:
    """JSON com uma linha por município; a primeira linha traz os nomes dos campos."""
    L = [list(d.columns)] + [[_v(x) for x in l] for l in d.astype(object).itertuples(index=False, name=None)]
    return "[\n" + ",\n".join(json.dumps(l, ensure_ascii=False, separators=(",", ":"), allow_nan=False) for l in L) + "\n]\n"


def mapa(d: pd.DataFrame, escala: int = 1000) -> dict:
    """Quebra os contornos em arcos: cada fronteira aparece uma vez e é usada pelos dois vizinhos."""
    uf = dict(zip(d.cod_ibge, d.uf)); aneis, viz = [], {}
    for g in json.loads(MALHA.read_text())["features"]:
        cod, G = int(g["properties"]["codarea"]), g["geometry"]
        for pol in ([G["coordinates"]] if G["type"] == "Polygon" else G["coordinates"]):
            for an in pol:
                p = [(round(x * escala), round(y * escala)) for x, y, *_ in an]; p = [a for a, b in zip(p, p[1:]) if a != b]
                if len(p) < 3: continue
                aneis.append((cod, p))
                for a, b in zip(p, p[1:] + p[:1]): viz.setdefault((min(a, b), max(a, b)), set()).add(cod)
    chave = lambda a, b: frozenset(viz[(min(a, b), max(a, b))])
    arcos, idx, forma = [], {}, {}
    for cod, p in aneis:
        n = len(p); k = [chave(p[i], p[(i + 1) % n]) for i in range(n)]; cortes = [i for i in range(n) if k[i] != k[i - 1]] or [min(range(n), key=lambda i: p[i])]
        refs = []
        for a, b in zip(cortes, cortes[1:] + [cortes[0] + n]):
            t = tuple(p[i % n] for i in range(a, b + 1)); inv = t[::-1]; t0, sinal = (t, 0) if t <= inv else (inv, 1)
            if t0 not in idx:
                lados = {uf[c] for c in k[a]}; idx[t0] = len(arcos)
                arcos.append([0 if len(k[a]) > 1 and len(lados) == 1 else 1 if len(lados) > 1 else 2, *t0[0], *[v for u, w in zip(t0, t0[1:]) for v in (w[0] - u[0], w[1] - u[1])]])      # 0 dentro do Estado, 1 divisa, 2 contorno do país
            refs.append(idx[t0] * 2 + sinal)
        forma.setdefault(cod, []).append(refs)
    return {"escala": escala, "arcos": arcos, "formas": {str(c): forma[c] for c in sorted(forma)}}


def limites() -> dict:
    """População contra os limites do FPM, só em contagens: nenhuma cidade é identificada. Cidade com população igual ao limite fica na faixa de baixo."""
    p = ler(6, "populacoes_referencia"); L = fpm.LIMIARES[:15]; seis = L[:6]; coef = [c for _, c in fpm.FAIXAS[:16]]; largura = 283; bordas = np.arange(6792, 33960 + 1, largura)      # 283 x 12 = 3.396: toda borda de faixa até 30.564 cai numa divisa de barras
    conta = lambda x, a, b: int(((x > a) & (x <= b)).sum()); perto = lambda x, l, a, b: conta(x, l * (1 + a / 100), l * (1 + b / 100)); anos = []
    tipo = {2007.: "Contagem 2007", 2010.: "Censo 2010", 2022.: "Prévia do Censo 2022", 2022.5: "Censo 2022"}
    for a, g in p.groupby("ano_pop"):
        x = g["pop"].values; anos.append(dict(id=str(a).replace(".0", ""), nome=tipo.get(a, f"Estimativa de {int(a)}"), contou=a in tipo, n=len(x), barras=[conta(x, u, u + largura) for u in bordas[:-1]],
                                              dist=[sum(perto(x, l, d, d + 2) for l in seis) for d in range(-10, 10, 2)], lim=[[perto(x, l, -2, 0), perto(x, l, 0, 2)] for l in L], meio=[sum(perto(x, m, *f) for m in [(u + v) / 2 for u, v in zip([6792] + seis, seis)]) for f in ((-2, 0), (0, 2))]))
    w = p.pivot(index="cod_ibge", columns="ano_pop", values="pop"); dist = lambda a: pd.concat([100 * (v / l - 1) for l in seis for v in [w[a][(w[a] > .9 * l) & (w[a] <= 1.1 * l)]]])      # +-10% dos seis primeiros não se sobrepõem
    d24, d22 = dist(2024.), dist(2022.5); k = d24[(d24 > 2) & (d24 <= 6)].index; o = d22.reindex(k)
    return dict(limites=L, coef=coef, inicio=6792, largura=largura, anos=anos, origem2024=dict(total=len(k), de_0_a_2=int(((o > 0) & (o <= 2)).sum()), de_0_a_4=int(((o > 0) & (o <= 4)).sum())))


def _tabela_md(txt: str, titulo: str):
    corpo = txt.split(titulo, 1)[1]; L = [l for l in corpo.split("\n# ")[0].splitlines() if l.startswith("|")][2:]
    return [[re.sub(r"\*\*", "", c).strip() for c in l.strip().strip("|").split("|")] for l in L]


def textos() -> dict:
    md = (config.ROOT / "relatorios" / "executivo" / "relatorio_executivo.md").read_text(encoding="utf-8")
    hip = _tabela_md(md, "# Quanto confiar em cada resposta"); cuid = [re.sub(r"\*\*", "", l[2:]) for l in md.split("# Cuidados ao citar", 1)[1].split("\n# ")[0].splitlines() if l.startswith("- ")]
    sem = [re.sub(r"\*\*", "", l[2:]) for l in md.split("# O que o estudo não responde", 1)[1].split("\n# ")[0].splitlines() if l.startswith("- ")]
    assert len(hip) == 13 and len(cuid) == 5 and len(sem) == 5, (len(hip), len(cuid), len(sem))
    cf = ler(5, "resumo_confianca").set_index("ranking"); nomes = {"r1": 1, "r2": 2, "r3": 3, "r4": 4, "r5": 5, "r3_condicoes": 6}
    conf = {str(v): dict(n=int(cf.municipios[k]), largura=round(float(cf.largura_mediana_pct[k])), sem_posicao=round(100 * float(cf["sem posição definida"][k] / cf.municipios[k]))) for k, v in nomes.items()}
    rs = ler(7, "fpm_resumo").set_index("cenario"); r2 = ler(2, "cenarios_resumo").set_index("cenario"); cen = {}
    for k, l in zip(CENARIOS, rs.index[1:]):
        x = rs.loc[l]; cen[k] = dict(titulo=l, ganham=int(x.ganham), perdem=int(x.perdem), muda_bi=round(x.muda_de_maos_bi, 1), perdem20=int(x.perdem_mais_20pct_receita), pobre=round(x.fpm_hab_mais_pobre / rs.fpm_hab_mais_pobre.iloc[0] * 100 - 100))
    for k, l in zip(CENARIOS2, r2.index[1:]):
        x = r2.loc[l]; cen[k] = dict(titulo=l, ganham=int(x.ganham), perdem=int(x.perdem), muda_bi=round(x.valor_redistribuido_bi, 1), perdem20=int(x.perdem_mais_20pct_receita), pobre=round(x.fpm_pc_quinto_mais_pobre / r2.fpm_pc_quinto_mais_pobre.iloc[0] * 100 - 100))
    fu, co = ler(7, "fusao_resumo").set_index("cenario").loc["Todas até 5 mil hab."], ler(7, "compartilhar_resumo").iloc[0]
    v = lambda x: round(float(x), 1); econ = dict(fundir=dict(papel=v(fu.contabil_central), real=v(fu.realizavel_ano10_central), real_i=v(fu.realizavel_ano10_ic_inf), real_s=v(fu.realizavel_ano10_ic_sup), fpm=v(fu.fpm_perdido_bi)),
                                                 dividir=dict(papel=v(co.contabil_central), real=v(co.realizavel_ano10_central), real_i=v(co.realizavel_ano10_ic_inf), real_s=v(co.realizavel_ano10_ic_sup), cidades=int(co.municipios)))
    from . import executivo_dados as D
    n = D.numeros(); m = n.met; L = [("Conta teórica, todas as áreas", "Economia contábil teórica", "--v3"), ("Condicionada à receita", "Economia condicionada à receita", "--s2"), ("10º ano, serviços sem mudança", "Realizável no 10º ano, serviços fixos", "--s2"), ("10º ano, serviços pela curva com receita", "Realizável no 10º ano, serviços pela curva com receita", "--s2"), ("FPM que iria para outras cidades (não é economia)", "FPM que vai para outras cidades", "--v1")]
    econ["fusao"] = [dict(nome=a, valor=v(m.central[k]), inf=None if pd.isna(m.faixa90_inf[k]) else v(m.faixa90_inf[k]), sup=None if pd.isna(m.faixa90_sup[k]) else v(m.faixa90_sup[k]), cor=c) for a, k, c in L]; li = n.lim; econ["limiar_ano10"] = v(li[li.taxa.isna()].limiar_pct.iloc[0]); econ["limiar_vp"] = [v(li[li.taxa.notna()].limiar_pct.min()), v(li[li.taxa.notna()].limiar_pct.max())]
    V, W = "Versão auditada: 2014 a 2022", "Efeito fixo por cidade e período (só dentro dos períodos)"; M = [("Receita, 2014 a 2022", V, "l_rec"), ("Receita, dentro dos períodos", W, "l_rec"), ("Despesa, 2014 a 2022", V, "l_desp"), ("Despesa, dentro dos períodos", W, "l_desp"), ("Despesa, com reta própria", "Reta própria de cada cidade", "l_desp"), ("Despesa, só 2019 a 2022", "Só 2019 a 2022", "l_desp")]; pct = lambda c: [round(float(n.esp(k, y)[c]), 1) for _, k, y in M]
    efeito = dict(rotulos=[a for a, _, _ in M], valor=pct("efeito_10pct"), inf=pct("ic_inf"), sup=pct("ic_sup"), ips=[round(float(x), 2) for x in (n.ips.efeito_10pct, n.ips.ic_inf, n.ips.ic_sup)])
    motivos = {}
    for m in ler(5, "municipios_sem_ranking").itertuples(): motivos.setdefault(str(m.cod_ibge), {})[m.ranking[1:]] = m.motivo
    return dict(faixas=FAIXAS, portes=PORTES, faixas_fpm=FAIXAS_FPM, componentes=COMPONENTES, hipoteses=hip, cuidados=cuid, sem_resposta=sem, confianca=conf, cenarios=cen, economia=econ, efeito=efeito, motivos=motivos, populacao=limites())
