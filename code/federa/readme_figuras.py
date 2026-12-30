"""Gráficos feitos para o README (PNG, tema claro). Leem processed/ e não calculam nada novo. Uso: python3 -I code/run_readme.py"""
from __future__ import annotations
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch
from . import config, fpm
from .fase2_figuras import AZUL, LARANJA, CINZA, TINTA, br
from .executivo_dados import FAIXAS

FIG = config.ROOT / "relatorios" / "leiame"; CLARO = "#9cc3f2"
ler = lambda f, n: pd.read_parquet(config.PROCESSED / f"fase{f}" / f"{n}.parquet")
RAMPA = ["#dbe9fb", "#b0d0f6", "#7fb1ee", "#4a90e2", "#1f66bf", "#0c3b78"]; CORTES = [500, 1000, 2000, 4000, 8000]


def _fim(fig, nome, titulo, sub, fonte, topo=.86):
    h = fig.get_figheight(); fig.text(.012, 1 - .1 / h, titulo, fontsize=12.5, fontweight="bold", va="top"); fig.text(.012, 1 - .4 / h, sub, fontsize=9.3, color=CINZA, va="top"); fig.text(.012, .08 / h, f"Fontes: {fonte}. Elaboração: Projeto Federa.", fontsize=7.8, color=CINZA)
    fig.tight_layout(rect=(0, .3 / h, 1, topo), w_pad=2); FIG.mkdir(parents=True, exist_ok=True); fig.savefig(FIG / f"{nome}.png", dpi=170); plt.close(fig)


def _limpo(ax): ax.set_xticks([]); ax.grid(False); ax.spines["bottom"].set_visible(False)


def fatias():
    f = ler(7, "base_fase7").assign(faixa=lambda d: d.faixa.astype(str)).groupby("faixa").agg(p=("pop2025", "sum"), v=("fpm_atual", "sum")).loc[FAIXAS]; f = 100 * f / f.sum(); y = np.arange(len(f))[::-1]
    fig, ax = plt.subplots(figsize=(8.8, 4.9)); ax.hlines(y, f[["p", "v"]].min(axis=1), f[["p", "v"]].max(axis=1), color="#d4d4d4", lw=2.5)
    for c, cor, n in (("p", LARANJA, "Parte da população"), ("v", AZUL, "Parte do FPM")): ax.plot(f[c], y, "o", ms=9, color=cor, mec="white", mew=1.5, label=n)
    for i, a, b in zip(y, f.p, f.v):
        for v, lado in ((min(a, b), -1), (max(a, b), 1)): ax.annotate(br(v, 1) + "%", (v, i), xytext=(9 * lado, 0), textcoords="offset points", va="center", ha="left" if lado > 0 else "right", fontsize=9)
    ax.set_yticks(y, FAIXAS); _limpo(ax); ax.set_xlim(-2, 36); ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, .3), fontsize=9.5)
    _fim(fig, "r1_quem_fica_com_o_fundo", "As cidades pequenas ficam com uma parte do fundo maior que a parte delas na população", "Cidades por número de habitantes, 2025", "Tesouro Nacional e IBGE")


def regra():
    b = ler(7, "base_fase7"); q = b.tcu_cota_unitaria_uf.median(); x = np.arange(1000, 50941, 20); v = fpm.coeficiente(x) * q; fig, ax = plt.subplots(1, 2, figsize=(8.8, 4.1)); saltos = np.flatnonzero(np.diff(v)) + 1; a, z = v / 1e6, v / x
    for s, eixo, d, t, lim in ((a, ax[0], 0, "Quanto a cidade recebe (R$ milhões por ano)", 60), (z, ax[1], 0, "Quanto isso dá por morador (R$ por ano)", 17000)):
        for p in np.split(np.arange(len(x)), saltos): eixo.plot(x[p] / 1000, s[p], color=AZUL, lw=2.2, solid_capstyle="round")
        eixo.set_title(t, fontsize=10, loc="left", color=TINTA); eixo.set_xlabel("Habitantes (mil)"); eixo.set_xticks([1, 10, 20, 30, 40, 50]); eixo.set_ylim(0, lim); eixo.grid(axis="x", visible=False); eixo.yaxis.set_major_formatter(plt.FuncFormatter(lambda k, _: br(k)))
    ax[0].annotate("De mil a 10,2 mil moradores,\no valor é o mesmo", (5, a[0]), xytext=(1.5, 47), fontsize=9, color=TINTA, arrowprops=dict(arrowstyle="-", color=CINZA, lw=.8)); ax[1].annotate(f"Mil moradores: R$ {br(z[0], 0)}", (1, z[0]), xytext=(8, -2), textcoords="offset points", va="center", fontsize=9); k = int(np.flatnonzero(x == 10180)[0]); ax[1].annotate(f"10,2 mil: R$ {br(z[k], 0)}", (10.18, z[k]), xytext=(14, 4500), fontsize=9, arrowprops=dict(arrowstyle="-", color=CINZA, lw=.8))
    _fim(fig, "r2_como_a_regra_funciona", "A regra paga em degraus, e a cidade menor costuma receber mais por pessoa", "Cidade do interior em um Estado com cota mediana, valores de 2025, sem proteções legais", "Decreto-Lei 1.881/1981, Tesouro Nacional e TCU")


def mapa():
    b = ler(7, "base_fase7"); m = (b.fpm_atual / b.pop2025).set_axis(b.cod_ibge).to_dict(); Q, K = [], []
    for f in json.loads((config.RAW / "ibge" / "malha" / "municipios_qualidade_minima.geojson").read_text())["features"]:
        g = f["geometry"]; v = m.get(int(f["properties"]["codarea"])); c = "#f4f4f4" if v is None or np.isnan(v) else RAMPA[np.searchsorted(CORTES, v)]
        for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]): Q.append(np.array(p[0])[:, :2]); K.append(c)
    fig, ax = plt.subplots(figsize=(8.8, 8.2)); ax.add_collection(PolyCollection(Q, facecolors=K, edgecolors="white", linewidths=.1)); ax.set_xlim(-74.5, -33); ax.set_ylim(-34, 5.6); ax.set_aspect(1.03); ax.axis("off")
    R = ["até 500", "500 a 1.000", "1.000 a 2.000", "2.000 a 4.000", "4.000 a 8.000", "mais de 8.000"]; n = np.bincount(np.searchsorted(CORTES, np.array(list(m.values()))), minlength=6); ax.legend([Patch(color=c) for c in RAMPA], [f"{r}  ({br(k)} cidades)" for r, k in zip(R, n)], title="R$ por morador em 2025", loc="lower left", frameon=False, fontsize=9.5, title_fontsize=10, alignment="left")
    _fim(fig, "r3_mapa_fpm_por_morador", "O FPM por morador varia muito de uma cidade para a vizinha", "Áreas grandes chamam mais atenção no mapa, mas não têm mais gente", "Tesouro Nacional e IBGE", .93)


def tempo():
    t = ler(7, "fpm_crescimento_real"); fig, ax = plt.subplots(figsize=(8.8, 3.7)); ax.bar(t.ano, t.fpm_real_bi, .5, color=AZUL); ax.set_xticks(t.ano); ax.set_yticks([]); ax.grid(False); ax.set_ylim(0, 225)
    for a, v in zip(t.ano, t.fpm_real_bi): ax.text(a, v + 4, br(v), ha="center", fontsize=9.5)
    _fim(fig, "r4_o_fundo_no_tempo", f"O fundo cresceu {br(100 * (t.fpm_real_bi.iloc[-1] / t.fpm_real_bi.iloc[0] - 1))}% acima da inflação entre 2018 e 2025", "FPM pago por ano, em bilhões de reais de 2025", "Tesouro Nacional e Banco Central (IPCA)", .84)


def dependencia():
    d = ler(2, "p4_dependencia_faixa").assign(faixa=lambda x: x.faixa.astype(str)).set_index("faixa").loc[FAIXAS]; h = ler(4, "sih_faixas").assign(faixa=lambda x: x.faixa.astype(str)); h = h[h.faixa != "Brasil"]; fig, ax = plt.subplots(1, 2, figsize=(8.8, 4.2))
    for eixo, nomes, v, t in ((ax[0], FAIXAS, 100 * d.transferencias_sobre_receita.values, "Parte da receita que vem de repasses\n(município mediano)"), (ax[1], h.faixa.tolist(), h.pct_fora.values, "Internações do SUS feitas em outra cidade\n(2024)")):
        y = np.arange(len(nomes))[::-1]; eixo.barh(y, v, .55, color=AZUL); eixo.set_yticks(y, nomes); _limpo(eixo); eixo.set_xlim(0, 118); eixo.set_title(t, fontsize=10, loc="left", color=TINTA)
        for i, k in zip(y, v): eixo.text(k + 1.5, i, br(k) + "%", va="center", fontsize=9.3)
    _fim(fig, "r5_dependencia", "Quanto menor a cidade, mais ela depende de repasses e de hospitais vizinhos", "Cidades por número de habitantes. As faixas dos dois lados não são as mesmas.", "Tesouro Nacional, IBGE e Ministério da Saúde", .85)


def ideb():
    t = pd.read_csv(config.PROCESSED / "novos_dados" / "ideb_fpm.csv"); e = ["Ideb, rede municipal, 2015 a 2021", "Só dentro dos períodos", "Reta própria de cada cidade", "Sem 2021", "2009 a 2021", "Exposição de quatro anos"]; R = ["Resultado principal", "Só dentro de cada período", "Com tendência própria", "Sem 2021 (pandemia)", "De 2009 a 2021", "FPM de quatro anos"]; fig, ax = plt.subplots(1, 2, figsize=(8.8, 3.9), sharey=True); y = np.arange(len(e))[::-1]
    for eixo, et, n in zip(ax, ("iniciais", "finais"), ("Anos iniciais (1º ao 5º)", "Anos finais (6º ao 9º)")):
        q = t[t.etapa == et].set_index("especificacao").loc[e]; eixo.axvline(0, color=TINTA, lw=.8); eixo.hlines(y, q.ic_inf, q.ic_sup, color=CLARO, lw=4); eixo.plot(q.efeito_10pct, y, "o", ms=8, color=AZUL, mec="white", mew=1.3); eixo.set_yticks(y, R); _limpo(eixo); eixo.set_xlim(-.05, .125); eixo.set_ylim(-.6, len(e) - .4); eixo.set_title(n, fontsize=10, loc="left", color=TINTA)
        for i, v, s in zip(y, q.efeito_10pct, q.ic_sup): eixo.annotate(("+" if v > 0 else "") + br(v, 3), (s, i), xytext=(6, 0), textcoords="offset points", va="center", fontsize=9)
    _fim(fig, "r6_ideb", "Nas escolas, o efeito do FPM não foi detectado no teste principal", "Mudança no Ideb (0 a 10) com 10% a mais de FPM, na mesma cidade. Faixa clara: intervalo de 95%. Alguns testes extras dão positivo.", "Inep, Tesouro Nacional e IBGE", .84)


def todas(): fatias(); regra(); mapa(); tempo(); dependencia(); ideb()
