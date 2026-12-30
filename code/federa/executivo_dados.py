"""Números do relatório executivo. Só lê as tabelas prontas das Fases II a VII; nada é recalculado por modelo aqui."""
from __future__ import annotations
from types import SimpleNamespace as N
import numpy as np
import pandas as pd
from . import config

FAIXAS = ["até 5 mil", "5 a 10,2 mil", "10,2 a 17 mil", "17 a 30,6 mil", "30,6 a 50,9 mil", "50,9 a 101,9 mil",
          "101,9 a 156,2 mil", "156,2 a 500 mil", "mais de 500 mil"]
QUATRO = {4106902: "Curitiba/PR", 4315149: "Presidente Lucena/RS", 4300554: "Alto Alegre/RS", 4314902: "Porto Alegre/RS"}
FUSAO, PARTILHA = "Todas até 5 mil hab.", "até 20 mil hab., grupos de 50 mil"


def ler(fase: int, nome: str) -> pd.DataFrame:
    return pd.read_parquet(config.PROCESSED / f"fase{fase}" / f"{nome}.parquet")


def fpm_por_faixa() -> pd.DataFrame:
    """FPM de 2025 por morador em cada faixa (total da faixa ÷ população da faixa) e pobreza do município mediano."""
    m = ler(7, "fpm_municipios")
    m["faixa"] = m.faixa.astype(str)
    g = m.groupby("faixa").agg(cidades=("cod_ibge", "size"), pop=("pop2025", "sum"), fpm=("fpm_A_atual", "sum")).loc[FAIXAS]
    g["fpm_hab"] = g.fpm / g["pop"]
    g["pop_pct"], g["fpm_pct"] = 100 * g["pop"] / g["pop"].sum(), 100 * g.fpm / g.fpm.sum()
    p = ler(2, "p1_fpm_por_habitante_faixa")
    p.index = p.faixa.astype(str)
    g["pobreza_pct"], g["fpm_hab_mediana"] = 100 * p.pobreza_mediana, p.fpm_pc_mediana
    return g


def porte() -> pd.DataFrame:
    """Gasto a mais para os mesmos resultados (custo) e resultado com o mesmo gasto (serviços), por porte."""
    c = ler(4, "sih_custo_porte")
    c = c[c.despesa == "gasto"].set_index("faixa")[["dif_pct", "ic_inf", "ic_sup"]]
    s = ler(3, "porte_faixas")
    s = s[(s.resultado == "servicos") & (s.comparacao == "com controles e mesmo gasto")].set_index("faixa")[["dif", "ic_inf", "ic_sup"]]
    return c.join(s.add_prefix("serv_"))


def numeros() -> N:
    f = fpm_por_faixa(); T = f.fpm.sum()
    p = porte(); ex = ler(2, "p6_excesso_e_parte_fixa").set_index("grupo").loc["até 5 mil"]; fx = ler(2, "p6_parte_fixa").fixo_mi
    dep = ler(2, "p4_dependencia_faixa").set_index("faixa").loc["Brasil"]
    sih = ler(4, "sih_faixas").set_index("faixa"); cp = ler(4, "sih_custo_porte")
    aj = cp[cp.despesa.str.startswith("internações reais") & (cp.faixa == "até 5 mil")].dif_pct
    conf = ler(5, "resumo_confianca").set_index("ranking"); q = ler(5, "quadro_municipios").set_index("cod_ibge")
    top = q[q.r1_posicao <= 20]; tc = top[top.r3_posicao.notna()]; r3b = ler(5, "ranking_3_nacional").set_index("cod_ibge")
    ef = ler(6, "serra_efeito_fixo").set_index(["bloco", "variavel"]); dens = ler(6, "densidade_por_ano")
    soc = ler(6, "serra_efeitos"); ips = soc[soc.principal & (soc.variavel == "ips")].iloc[0]
    r = ler(7, "fpm_resumo"); so = ler(7, "fpm_sorteio_pesos"); oc = ler(7, "fpm_outros_criterios"); ig = oc[oc.criterio.str.startswith("Parte")]
    tr = ler(7, "gradual_trajetorias"); tr = tr[(tr.destino == "necessidades com metade da escala") & (tr.ano == 10)].set_index("caminho")
    fu = ler(7, "fusao_resumo").set_index("cenario"); ff = ler(7, "fusao_por_funcao"); co = ler(7, "compartilhar_resumo").set_index("cenario").loc[PARTILHA]
    ref = ler(7, "fusao_referencia_externa"); pol = ler(7, "polos_resumo"); ps = ler(7, "polos_municipios"); qd = ler(7, "economias_quadro")
    pob = ler(7, "fpm_por_pobreza"); cen = lambda n: r[r.cenario.str.startswith(n)].iloc[0]
    fam = ler(6, "despesa_familia"); g = lambda v: fam[(fam.variavel == v) & ~fam.tipo.isin(["inferência"])]; esp = lambda e, v="l_desp": fam[(fam.especificacao == e) & (fam.variavel == v)].iloc[0]; dfs = ler(6, "despesa_defasagens").set_index(["variavel", "modelo"]); eq = ler(6, "equivalencia").set_index(["comparacao", "variavel"])
    met = ler(7, "fusao_metricas"); met["medida"] = met.medida.str.strip(); met = met.set_index("medida"); lim = ler(7, "fusao_limiares"); ema = ler(7, "fusao_emancipacoes").set_index("area"); den = ler(7, "fpm_perdas_por_denominador").set_index("cenario").loc["P2_necessidades"]
    pn = ler(2, "p4_uniao_e_estado"); dir_ = pn.mediana.iloc[0]
    dm = ler(3, "diferencial_modelos").set_index("modelo"); ds = ler(3, "diferencial_suporte").set_index("variavel")
    return N(vp=ler(7, "fusao_valor_presente"), dir_=dir_, fam=fam, g=g, esp=esp, dfs=dfs, eq=eq, met=met, lim=lim, ema=ema, den=den, dm=dm, ds=ds, f=f, T=T, p=p, ex=ex, fx=fx, dep=dep, sih=sih, aj=aj, conf=conf, q=q, top=top, tc=tc, r3b=r3b, ef=ef, dens=dens, ips=ips, r=r, so=so, ig=ig, tr=tr,
             fu=fu.loc[FUSAO], fu20=fu.loc["Todas até 20 mil hab."], ff=ff[ff.cenario == FUSAO].set_index("funcao"), co=co, ref=ref[ref.cenario == FUSAO], pol=pol, ps=ps, qd=qd, pob=pob, cen=cen)
