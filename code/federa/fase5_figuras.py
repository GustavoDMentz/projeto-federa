"""Gráficos da Fase V (PNG, tema claro)."""
from __future__ import annotations
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from . import config, fase3_figuras as G3, fase5_rankings as K
from .fase2_figuras import AZUL, LARANJA, CINZA, TINTA, br
from .fase3_modelos import FXN
from .fase5_dados import ler

FIG = config.ROOT / "relatorios" / "fase5" / "figuras"
SRC = "Fontes: IPS Brasil 2026, Tesouro Nacional (DCA/SICONFI 2019-2025), IBGE (Censos 2010 e 2022), DATASUS (SIH 2024). Elaboração: Projeto Federa."
COR = dict(zip(K.CLASSES, ["#1b5fae", "#9cc4f2", "#e3e3e3", "#f9c3a3", "#d9551a"]))


def _fim(*a, **k): G3.FIG = FIG; k.setdefault("rodape", SRC); G3._fim(*a, **k)


def top20():
    f = ler("fichas_top20"); y = np.arange(len(f))[::-1]; fig, ax = plt.subplots(figsize=(10, 8.2)); cor = [AZUL] * 20 + [LARANJA]; ax.hlines(y, f.r1_pos_inf, f.r1_pos_sup, color=cor, lw=2.2, alpha=.5); ax.scatter(f.r1_posicao, y, s=58, color=cor, edgecolor="white", linewidth=1.2, zorder=3); ax.set_xscale("log")
    ax.set_xticks([1, 5, 20, 100, 500, 1114], ["1º", "5º", "20º", "100º", "500º", "1.114º\n(quinto superior)"]); ax.minorticks_off(); ax.set_xlim(.9, 3200); ax.set_yticks(y, [f"{m}/{u}" for m, u in zip(f.municipio, f.uf)]); ax.grid(axis="y", visible=False); ax.axvline(20, color=CINZA, lw=.9, ls=":")
    for i, a, b in zip(y, f.r1_pos_inf, f.r1_pos_sup): ax.annotate(f"{br(a)}º a {br(b)}º", (b, i), xytext=(7, 0), textcoords="offset points", va="center", fontsize=8.5, color=CINZA)
    _fim(fig, "f1_top20_intervalos", "A liderança do IPS é disputada: a ordem exata das 20 primeiras não se sustenta", "Ponto: posição publicada. Linha: onde a cidade ficaria em 95% das simulações. Porto Alegre, em laranja, não está entre as 20. Escala logarítmica.", topo=.9)


def quadro():
    f = ler("fichas_top20"); c = [("r1_posicao", "IPS\noriginal"), ("posicao_sem_sobreposicao", "IPS sem os 10\nindicadores\nsobrepostos"), ("r3_posicao", "Ajustado pela\ncapacidade\nfiscal"), ("r5_posicao", "Ajustado pelo\nuso regional"), ("r3_posicao_com_condicoes", "Capacidade e\ncondições\nsociais")]
    V = f[[k for k, _ in c]].astype(float).values; q = np.digitize(V, [20.5, 100.5, 556.5, 1114.5]); q = np.where(np.isnan(V), 5, q); pal = ["#1b5fae", "#5c9fe8", "#a9cdf5", "#dcebfb", "#ededed", "#ffffff"]; fig, ax = plt.subplots(figsize=(10, 8.8))
    for i in range(V.shape[0]):
        for j in range(V.shape[1]): ax.add_patch(plt.Rectangle((j + .02, len(f) - 1 - i + .05), .96, .9, color=pal[q[i, j]])); ax.text(j + .5, len(f) - .5 - i, "sem contas" if np.isnan(V[i, j]) else f"{br(V[i, j])}º", ha="center", va="center", fontsize=9.5, color="white" if q[i, j] == 0 else TINTA if q[i, j] < 5 else CINZA)
    ax.set_xlim(0, len(c)); ax.set_ylim(0, len(f)); ax.set_xticks(np.arange(len(c)) + .5, [t for _, t in c], color=TINTA, fontsize=9.5); ax.xaxis.tick_top(); ax.set_yticks(len(f) - .5 - np.arange(len(f)), [f"{m}/{u}" for m, u in zip(f.municipio, f.uf)]); ax.grid(False); ax.spines["bottom"].set_visible(False)
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=p) for p in pal[:5]], ["até 20º", "21º a 100º", "101º a 10% do país", "até 20% do país", "depois disso"], loc="upper center", bbox_to_anchor=(.45, -.01), ncol=5, frameon=False, fontsize=9)
    _fim(fig, "f2_top20_por_criterio", "Descontar o dinheiro muda pouco o topo; trocar indicadores muda muito", "Posição nacional estimada em cada critério. As posições têm margem larga: leia a cor, não o número exato.", topo=.9)


def confianca():
    r = ler("resumo_confianca").set_index("ranking"); o = [("r1", "1. IPS original"), ("r2", "2. Capacidade fiscal"), ("r3", "3. Ajustado pela capacidade"), ("r3_condicoes", "3b. E pelas condições sociais"), ("r4_dea", "4. Eficiência: DEA"), ("r4_sfa", "    Eficiência: SFA"), ("r4", "    Eficiência: os dois juntos"), ("r5", "5. Ajustado pelo uso regional")]
    fig, ax = plt.subplots(figsize=(11, 5)); y = np.arange(len(o))[::-1]; e = np.zeros(len(o)); n = np.array([r.municipios[k] for k, _ in o])
    for c in K.CLASSES:
        v = np.array([r.loc[k, c] for k, _ in o]) / n * 100; ax.barh(y, v, .62, left=e, color=COR[c], edgecolor="white", linewidth=1.5, label=c)
        for i, a, b in zip(y, v, e):
            if a >= 4: ax.text(b + a / 2, i, br(a) + "%", ha="center", va="center", fontsize=9, color="white" if c in (K.CLASSES[0], K.CLASSES[4]) else TINTA)
        e += v
    ax.set_yticks(y, [t for _, t in o]); ax.set_xticks([]); ax.set_xlim(0, 100); ax.grid(False); ax.spines["bottom"].set_visible(False); ax.legend(loc="upper center", bbox_to_anchor=(.42, 0), ncol=5, frameon=False, fontsize=8.5, handlelength=1, columnspacing=1.2)
    _fim(fig, "f3_confianca_por_ranking", "Capacidade fiscal é o ranking mais firme; eficiência técnica quase não separa as cidades", "Parte dos municípios em cada faixa, pelo intervalo de 95% da posição. Cinza: o intervalo atravessa o meio da lista.", topo=.88)


def porte():
    p = ler("porte_nos_rankings"); o = [("r1", "IPS original"), ("r2", "Capacidade fiscal"), ("r3", "Ajustado pela capacidade"), ("r3_condicoes", "Capacidade e condições sociais")]; fig, ax = plt.subplots(1, 4, figsize=(12.5, 4.5), sharey=True, sharex=True); y = np.arange(len(FXN))[::-1]
    for a, (k, t) in zip(ax, o):
        q = p[p.ranking == k].set_index("porte").loc[FXN]; a.barh(y, q.pct_no_quinto_superior, .6, color=AZUL); a.hlines(y, q.ic_inf, q.ic_sup, color=TINTA, lw=1); a.axvline(20, color=CINZA, lw=.9, ls=":"); a.set_title(t, fontsize=10, loc="left", color=TINTA); a.set_yticks(y, FXN); a.set_xlim(0, 112); a.set_xticks([]); a.grid(False); a.spines["bottom"].set_visible(False)
        for i, v, h in zip(y, q.pct_no_quinto_superior, q.ic_sup): a.text(max(v, h) + 3, i, br(v) + "%", va="center", fontsize=9)
    _fim(fig, "f4_porte", "Cidades grandes lideram o IPS, mas a vantagem some quando se comparam condições parecidas", "Parte das cidades de cada porte que está no quinto superior do país. Pontilhado: 20%, o esperado sem diferença entre portes. Traço: 95% das simulações.", topo=.84)


def mapa():
    r1 = ler("ranking_1_nacional").set_index("cod_ibge").faixa_posicao; t = ler("ranking_3_nacional").dropna(subset=["pos_inf_com_condicoes"]).set_index("cod_ibge"); r3 = pd.Series(K.classe(t.pos_inf_com_condicoes.values, t.pos_sup_com_condicoes.values, len(t)), index=t.index); fs = json.loads((config.RAW / "ibge" / "malha" / "municipios_qualidade_minima.geojson").read_text())["features"]
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 7))
    for a, s, tt in zip(ax, (r1, r3), ("IPS original", "Ajustado por capacidade fiscal e condições sociais")):
        P, C = [], []
        for f in fs:
            g = f["geometry"]; c = COR.get(s.get(int(f["properties"]["codarea"])), "#ffffff")
            for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]): P.append(np.array(p[0])[:, :2]); C.append(c)
        a.add_collection(PolyCollection(P, facecolors=C, edgecolors="white", linewidths=.08)); a.set_xlim(-74.5, -34); a.set_ylim(-35, 5.6); a.set_aspect(1.03); a.axis("off"); a.set_title(tt, fontsize=11, loc="left", color=TINTA)
    fig.legend([plt.Rectangle((0, 0), 1, 1, color=COR[c]) for c in K.CLASSES], K.CLASSES, loc="lower center", bbox_to_anchor=(.5, .025), ncol=5, frameon=False, fontsize=9)
    _fim(fig, "f5_mapa", "O contraste entre as regiões diminui muito quando se comparam cidades em condições parecidas", "Faixa de cada município pelo intervalo de 95% da posição. Áreas pequenas pesam menos no mapa do que na lista.", topo=.88)


def todas(*_):
    for f in (top20, quadro, confianca, porte, mapa): f()
