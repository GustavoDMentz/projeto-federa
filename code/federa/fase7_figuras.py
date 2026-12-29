"""Gráficos da Fase VII (PNG, tema claro)."""
from __future__ import annotations
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.ticker import FuncFormatter
from . import config, fase3_figuras as G3, fase7_dados as D, fase7_fpm as P, fase7_polos as C
from .fase2_figuras import AZUL, LARANJA, AGUA, CINZA, TINTA, GRADE, br

FIG = config.ROOT / "relatorios" / "fase7" / "figuras"
SRC = "Fontes: Tesouro Nacional (FPM de 2025, DCA/SICONFI), IBGE (Censo 2022, estimativas de 2025). Simulação hipotética. Elaboração: Projeto Federa."
sinal = lambda v, d=0: (("+" if round(v, d) > 0 else "") + br(0. if round(v, d) == 0 else v, d)).replace("-", "−")
FX = ["até 5 mil", "5 a 10,2 mil", "10,2 a 17 mil", "17 a 30,6 mil", "30,6 a 50,9 mil", "50,9 a 101,9 mil", "101,9 a 156,2 mil", "156,2 a 500 mil", "mais de 500 mil"]


def _fim(fig, *a, **k): G3.FIG = FIG; k.setdefault("rodape", SRC); G3._fim(fig, *a, **k)


def _barras(ax, nomes, v, fmt, titulo, lim):
    y = np.arange(len(nomes))[::-1]; ax.barh(y, v, .62, color=[AZUL if x >= 0 else LARANJA for x in v]); ax.axvline(0, color=TINTA, lw=.8); ax.set_yticks(y, nomes); ax.set_xticks([]); ax.grid(False); ax.spines["bottom"].set_visible(False); ax.set_xlim(*lim); ax.set_title(titulo, fontsize=10, loc="left", color=TINTA); w = lim[1] - lim[0]
    for i, x in zip(y, v): ax.text(x + (.015 if x >= 0 else -.015) * w, i, fmt(x), va="center", ha="left" if x >= 0 else "right", fontsize=9)


def fpm_faixa():
    t = D.ler("fpm_por_faixa").pivot(index="faixa", columns="cenario", values="variacao_pct").loc[FX]; fig, ax = plt.subplots(1, 4, figsize=(13.5, 4.8), sharey=True)
    for a, (k, n) in zip(ax, (("P1_por_habitante", "1. Igual por habitante"), ("P2_necessidades", "2. População, pobreza\ne necessidades"), ("P2b_com_escala", "2b. O mesmo, aceitando todo\no custo extra das pequenas"), ("P3_teto4", "3b. Teto de 4 vezes\na média por habitante"))): _barras(a, FX, t[P.NOMES[k]].values, lambda x: sinal(x) + "%", n, (-165, 270))
    _fim(fig, "f1_variacao_por_porte", "As cidades de até 5 mil habitantes perdem em todos os critérios; o tamanho da perda é que muda", "Variação do FPM de cada faixa de população em relação a 2025. O total nacional não muda.", topo=.82)


def sorteios():
    m = D.ler("fpm_municipios"); m["faixa"] = m.faixa.astype(str); K = ["perde em 95% ou mais", "depende dos pesos", "ganha em 95% ou mais"]; fig, ax = plt.subplots(1, 2, figsize=(12.5, 5), sharey=True)
    for a, (c, n) in zip(ax, (("situacao_sem_escala", "Sem considerar custo de escala"), ("situacao_com_escala", "Custo de escala sorteado, de zero a todo o medido"))):
        t = 100 * pd.crosstab(m.faixa, m[c], normalize="index").reindex(columns=K).fillna(0).loc[FX]; e = np.zeros(len(FX)); y = np.arange(len(FX))[::-1]
        for k, cor in zip(K, (LARANJA, "#d4d4d4", AZUL)):
            a.barh(y, t[k], .7, left=e, color=cor, edgecolor="white", linewidth=1.5, label=k[0].upper() + k[1:])
            for i, v, l in zip(y, t[k], e):
                if v >= 9: a.text(l + v / 2, i, br(v) + "%", ha="center", va="center", fontsize=8.5, color="white" if cor == AZUL else TINTA)
            e = e + t[k].values
        a.set_yticks(y, FX); a.set_xticks([]); a.grid(False); a.spines["bottom"].set_visible(False); a.set_xlim(0, 100); a.set_title(n, fontsize=10, loc="left", color=TINTA)
    h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, frameon=False, ncol=3, loc="upper left", bbox_to_anchor=(.005, .9), fontsize=9)
    _fim(fig, "f2_sorteio_de_pesos", "Mudar os pesos da pobreza e das necessidades quase não muda o lado das cidades pequenas", "Parte das cidades de cada faixa que ganha ou perde FPM em 4.000 sorteios de pesos, sem preferência por nenhum.", topo=.82)


def gradual():
    t = D.ler("gradual_ano_a_ano"); L = [("linear em 10 anos, fundo parado", LARANJA, "Troca em 10 anos", "-"), ("perda de até 1% da receita por ano", AGUA, "Perda de até 1% da\nreceita por ano", "-"), ("ninguém perde, fundo cresce 2% ao ano", AZUL, "Ninguém perde, fundo\ncresce 2% ao ano", "-"), ("ninguém perde, fundo cresce 4% ao ano", AZUL, "Ninguém perde, fundo\ncresce 4% ao ano", "--")]; fig, ax = plt.subplots(1, 2, figsize=(13, 5))
    for a, v, n in zip(ax, ("distorcao_eliminada_pct", "fpm_hab_ate5mil"), ("Parte da diferença eliminada (%)", "FPM por habitante nas cidades de até 5 mil (R$ de 2025)")):
        for k, c, r, e in L: q = t[(t.caminho == k) & (t.ano <= 20)]; a.plot(q.ano, q[v], color=c, lw=2, ls=e)
        a.set_title(n, fontsize=10, loc="left", color=TINTA); a.set_xlabel("Anos depois da mudança"); a.set_xticks(range(0, 21, 5)); a.set_xlim(0, 20); a.set_ylim(0, 108 if v.startswith("d") else 5600); a.grid(axis="x", visible=False); a.yaxis.set_major_formatter(FuncFormatter(lambda x, _: br(x)))
    fig.legend([plt.Line2D([], [], color=c, ls=e, lw=2) for _, c, _, e in L], [r.replace("\n", " ") for _, _, r, _ in L], frameon=False, ncol=4, loc="upper left", bbox_to_anchor=(.005, .9), fontsize=9)
    _fim(fig, "f3_reducao_gradual", "Se o fundo crescer, dá para reduzir boa parte da diferença sem tirar dinheiro de ninguém", "Destino: necessidades com metade do custo de escala (cenário 2c). População parada em 2025.", topo=.82)


def mapa():
    m = D.ler("fpm_municipios").set_index("cod_ibge").situacao_com_escala.map({"ganha em 95% ou mais": AZUL, "perde em 95% ou mais": LARANJA, "depende dos pesos": "#d4d4d4"}).fillna("#f4f4f4").to_dict(); Q, K = [], []
    for f in json.loads((config.RAW / "ibge" / "malha" / "municipios_qualidade_minima.geojson").read_text())["features"]:
        g = f["geometry"]; c = m.get(int(f["properties"]["codarea"]), "#f4f4f4")
        for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]): Q.append(np.array(p[0])[:, :2]); K.append(c)
    n = D.ler("fpm_municipios").situacao_com_escala.value_counts(); fig, ax = plt.subplots(figsize=(9, 9)); ax.add_collection(PolyCollection(Q, facecolors=K, edgecolors="white", linewidths=.12)); ax.set_xlim(-74.5, -33); ax.set_ylim(-34, 5.6); ax.set_aspect(1.03); ax.axis("off")
    ax.legend([plt.Line2D([], [], marker="s", ls="", ms=9, color=c) for c in (AZUL, LARANJA, "#d4d4d4")], [f"Ganha em quase todos os sorteios ({br(n['ganha em 95% ou mais'])})", f"Perde em quase todos ({br(n['perde em 95% ou mais'])})", f"Depende dos pesos ({br(n['depende dos pesos'])})"], loc="lower left", frameon=False, fontsize=9.5)
    _fim(fig, "f4_mapa_quem_ganha", "Quem ganha e quem perde quando o FPM segue população, pobreza e necessidades", "4.000 sorteios de pesos e de custo de escala. Quase todos: 95% ou mais dos sorteios.", topo=.91)


def economias():
    a, b = D.ler("compartilhar_resumo").iloc[0], D.ler("fusao_resumo").set_index("cenario").loc["Todas até 5 mil hab."]; f = D.ler("fusao_por_funcao"); f = f[(f.cenario == "Todas até 5 mil hab.") & f.funcao.isin(["Câmara", "Administração"])]; fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    for x, L, t in ((ax[0], [("Contábil: gastar como cidade maior", a.contabil_central, AZUL), ("Com a mesma receita", a.mesma_receita_central, AZUL), ("Realizável no 10º ano", a.realizavel_ano10_central, AZUL), ("Realizável no 1º ano", a.realizavel_ano1_central, AZUL)], f"Compartilhar o apoio administrativo\n{br(a.municipios)} cidades de até 20 mil em {br(a.grupos)} grupos"),
                    (ax[1], [("Contábil: todas as áreas", b.contabil_central, AZUL), ("Contábil: só administração e Câmara", f.contabil_central.sum(), AZUL), ("Realizável no 10º ano", b.realizavel_ano10_central, AZUL), ("Realizável no 1º ano", b.realizavel_ano1_central, AZUL), ("FPM que vai para outras cidades", b.fpm_perdido_bi, CINZA)], f"Fundir as cidades de até 5 mil habitantes\n{br(b.extintos)} deixam de existir")):
        y = np.arange(len(L))[::-1]; v = np.array([l[1] for l in L]); x.barh(y, v, .6, color=[l[2] for l in L]); x.set_yticks(y, [l[0] for l in L]); x.set_xticks([]); x.grid(False); x.spines["bottom"].set_visible(False); x.axvline(0, color=TINTA, lw=.8); x.set_xlim(min(0, v.min()) - (.6 if x is ax[0] else 0), v.max() * 1.18); x.set_title(t, fontsize=10, loc="left", color=TINTA)
        for i, z in zip(y, v): x.text(max(z, 0) + v.max() * .015, i, br(z, 1).replace("-", "−"), va="center", fontsize=9.5)
    _fim(fig, "f5_contabil_e_realizavel", "A maior parte da economia no papel não aparece quando se conta o que daria para realizar", "R$ bilhões por ano, em reais de 2025. O FPM perdido na fusão não é economia: vai para outras cidades do mesmo Estado.", topo=.82, rodape=SRC)


def polos():
    t = D.ler("polos_por_faixa").pivot(index="faixa", columns="cenario", values="saldo_hab").loc[FX]; fig, ax = plt.subplots(1, 3, figsize=(13, 4.8), sharey=True)
    for a, (k, n) in zip(ax, (("C1_uso_liquido", "6a. Quem usa paga"), ("C3_fundo_fpm", "6c. Fundo tirado do FPM de todos"), ("C5_fundo_so_excesso", "6e. Fundo só para polos que gastam\nmais que cidades parecidas"))): _barras(a, FX, t[C.NOMES[k]].values, sinal, n, (-430, 170))
    _fim(fig, "f6_compensacao_aos_polos", "Compensar os polos transfere dinheiro das cidades menores para as maiores", "Saldo por habitante ao ano, R$ de 2025. Conta do recurso próprio do polo, sem os repasses do SUS.", topo=.82, rodape="Fontes: Ministério da Saúde (SIH/SUS 2024, TabNet), Tesouro Nacional, IBGE. Simulação hipotética. Elaboração: Projeto Federa.")


def todas(): fpm_faixa(); sorteios(); gradual(); mapa(); economias(); polos()
