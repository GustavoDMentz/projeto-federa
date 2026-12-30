"""Gráficos do README, em versão clara e escura (o GitHub mostra a do tema de quem lê). Leem processed/ e não calculam nada novo. Uso: python3 -I code/run_readme.py"""
from __future__ import annotations
import json
from contextlib import contextmanager
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch
from . import config, fpm
from .fase2_figuras import AZUL, LARANJA, CINZA, TINTA, br
from .executivo_dados import FAIXAS

FIG = config.ROOT / "relatorios" / "leiame"; CLARO = "#9cc3f2"; FUNDO, FIO = "white", "#d4d4d4"
ler = lambda f, n: pd.read_parquet(config.PROCESSED / f"fase{f}" / f"{n}.parquet")
ESCURO = dict(AZUL="#4a90e2", LARANJA="#e8703a", TINTA="#e6edf3", CINZA="#9da7b3", CLARO="#a9cbf7", FUNDO="#0d1117", FIO="#3d444d", GRADE="#262c36", RAMPA=["#e8f1fd", "#bcd7f8", "#86b6f0", "#4a90e2", "#2163b8", "#123f82"])
EXEMPLOS = [1000, 5000, 10000, 20000, 50000, 100000]          # em São Paulo, a cidade mais próxima de cada tamanho que recebe exatamente a regra


@contextmanager
def escuro():
    """Troca as cores dos módulos de gráficos enquanto desenha. Não toca nos arquivos da versão clara."""
    from . import executivo_figuras as X, fase3_figuras as G3, fase5_figuras as F5, fase6_figuras as F6
    M = [__import__("sys").modules[__name__], X, G3, F5, F6]; antes = [(m, k, getattr(m, k)) for m in M for k in (*ESCURO, "FIG") if hasattr(m, k)]; e = ESCURO; T = dict(e, FIG=FIG / "escuro")
    try:
        for m, k, _ in antes: setattr(m, k, T[k])
        with plt.rc_context({"figure.facecolor": e["FUNDO"], "axes.facecolor": e["FUNDO"], "savefig.facecolor": e["FUNDO"], "text.color": e["TINTA"], "axes.labelcolor": e["CINZA"], "xtick.color": e["CINZA"], "ytick.color": e["CINZA"], "axes.edgecolor": e["FIO"], "grid.color": e["GRADE"], "legend.labelcolor": e["TINTA"]}): yield
    finally:
        for m, k, v in antes: setattr(m, k, v)


RAMPA = ["#dbe9fb", "#b0d0f6", "#7fb1ee", "#4a90e2", "#1f66bf", "#0c3b78"]; CORTES = [500, 1000, 2000, 4000, 8000]


def _fim(fig, nome, titulo, sub, fonte, topo=.86):
    h = fig.get_figheight(); fig.text(.012, 1 - .1 / h, titulo, fontsize=12.5, fontweight="bold", va="top"); fig.text(.012, 1 - .4 / h, sub, fontsize=9.3, color=CINZA, va="top"); fig.text(.012, .08 / h, f"Fontes: {fonte}. Elaboração: Projeto Federa.", fontsize=7.8, color=CINZA)
    fig.tight_layout(rect=(0, .3 / h, 1, topo), w_pad=2); FIG.mkdir(parents=True, exist_ok=True); fig.savefig(FIG / f"{nome}.png", dpi=170); plt.close(fig)


def _limpo(ax): ax.set_xticks([]); ax.grid(False); ax.spines["bottom"].set_visible(False)


def fatias():
    f = ler(7, "base_fase7").assign(faixa=lambda d: d.faixa.astype(str)).groupby("faixa").agg(p=("pop2025", "sum"), v=("fpm_atual", "sum")).loc[FAIXAS]; f = 100 * f / f.sum(); y = np.arange(len(f))[::-1]
    fig, ax = plt.subplots(figsize=(8.8, 4.9)); ax.hlines(y, f[["p", "v"]].min(axis=1), f[["p", "v"]].max(axis=1), color=FIO, lw=2.5)
    for c, cor, n in (("p", LARANJA, "Parte da população"), ("v", AZUL, "Parte do FPM")): ax.plot(f[c], y, "o", ms=9, color=cor, mec=FUNDO, mew=1.5, label=n)
    for i, a, b in zip(y, f.p, f.v):
        for v, lado in ((min(a, b), -1), (max(a, b), 1)): ax.annotate(br(v, 1) + "%", (v, i), xytext=(9 * lado, 0), textcoords="offset points", va="center", ha="left" if lado > 0 else "right", fontsize=9)
    ax.set_yticks(y, FAIXAS); _limpo(ax); ax.set_xlim(-2, 36); ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, .3), fontsize=9.5)
    _fim(fig, "r1_quem_fica_com_o_fundo", "As cidades pequenas ficam com uma parte do fundo maior que a parte delas na população", "Cidades por número de habitantes, 2025", "Tesouro Nacional e IBGE")


def exemplos():
    """Cidades reais de São Paulo: a mais próxima de cada tamanho, entre as que recebem exatamente a regra."""
    b = ler(7, "base_fase7"); q = b[(b.uf == "SP") & (b.tcu_situacao == "igual à regra")]; return pd.DataFrame([q.loc[(q.pop2025 - a).abs().idxmin()] for a in EXEMPLOS]).assign(mi=lambda d: d.fpm_atual / 1e6, pc=lambda d: d.fpm_atual / d.pop2025)


def regra():
    d = exemplos(); y = np.arange(len(d))[::-1]; N = [f"{m}\n{br(p)} moradores" for m, p in zip(d.municipio, d.pop2025)]; fig, ax = plt.subplots(1, 2, figsize=(8.8, 4.9), sharey=True)
    for eixo, v, f, t in ((ax[0], d.mi.values, lambda x: f"R$ {br(x)} milhões", "A prefeitura recebe por ano"), (ax[1], d.pc.values, lambda x: f"R$ {br(x)}", "Dividido por morador, dá")):
        eixo.barh(y, v, .5, color=AZUL); eixo.set_yticks(y, N); _limpo(eixo); eixo.set_xlim(0, v.max() * 1.42); eixo.set_title(t, fontsize=11, loc="left", color=TINTA)
        for i, x in zip(y, v): eixo.text(x + v.max() * .02, i, f(x), va="center", fontsize=10)
    a, c = d.iloc[0], d.iloc[2]; _fim(fig, "r2_como_a_regra_funciona", f"{a.municipio} tem {br(a.pop2025)} moradores e recebe o mesmo que {c.municipio}, com {br(c.pop2025)}", "Seis cidades reais de São Paulo que recebem exatamente o valor da regra, 2025", "Tesouro Nacional, TCU e IBGE", .87)


def todas_as_cidades():
    b = ler(7, "base_fase7").assign(pc=lambda d: d.fpm_atual / d.pop2025); b = b[b.pc.notna()]; k = b.capital.astype(bool); fig, ax = plt.subplots(figsize=(8.8, 5.4)); m = b.fpm_atual.sum() / b.pop2025.sum()
    ax.axhline(m, color=CINZA, lw=1.3, ls=(0, (5, 3)), zorder=1); ax.scatter(b.pop2025[~k], b.pc[~k], s=9, color=AZUL, alpha=.45, lw=0, label="Cidade do interior"); ax.scatter(b.pop2025[k], b.pc[k], s=34, color=LARANJA, edgecolor=FUNDO, lw=.8, label="Capital (regra própria)", zorder=3)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xticks([1e3, 1e4, 1e5, 1e6, 1e7], ["mil", "10 mil", "100 mil", "1 milhão", "10 milhões"]); ax.set_yticks([100, 300, 1000, 3000, 10000], [f"R$ {br(v)}" for v in (100, 300, 1000, 3000, 10000)]); ax.minorticks_off(); ax.set_xlim(700, 1.7e7); ax.set_ylim(38, 27000); ax.grid(axis="x", visible=False); ax.set_xlabel("Moradores"); ax.text(1.55e7, m * 1.08, f"Média do país: R$ {br(m)}", ha="right", fontsize=9.3)
    for c, dx, dy, h in (("Serra da Saudade", 9, 5, "left"), ("São Paulo", 0, 11, "center"), ("Guarulhos", -9, -10, "right")): x = b[(b.municipio == c)].iloc[0]; ax.annotate(f"{c}: R$ {br(x.pc)}", (x.pop2025, x.pc), xytext=(dx, dy), textcoords="offset points", ha=h, fontsize=9.3)
    g = ax.legend(frameon=False, loc="lower left", fontsize=9.5); [z.set_alpha(1) for z in g.legend_handles]; [z.set_sizes([40]) for z in g.legend_handles]
    _fim(fig, "r7_todas_as_cidades", "Cada ponto é uma cidade: quanto menor, em geral mais FPM por morador", "FPM por morador em 2025. As escalas crescem por multiplicação (logarítmicas), não por soma.", "Tesouro Nacional e IBGE", .88)


def mapa():
    b = ler(7, "base_fase7"); m = (b.fpm_atual / b.pop2025).set_axis(b.cod_ibge).to_dict(); Q, K = [], []
    for f in json.loads((config.RAW / "ibge" / "malha" / "municipios_qualidade_minima.geojson").read_text())["features"]:
        g = f["geometry"]; v = m.get(int(f["properties"]["codarea"])); c = FIO if v is None or np.isnan(v) else RAMPA[np.searchsorted(CORTES, v)]
        for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]): Q.append(np.array(p[0])[:, :2]); K.append(c)
    fig, ax = plt.subplots(figsize=(8.8, 8.2)); ax.add_collection(PolyCollection(Q, facecolors=K, edgecolors=FUNDO, linewidths=.1)); ax.set_xlim(-74.5, -33); ax.set_ylim(-34, 5.6); ax.set_aspect(1.03); ax.axis("off")
    R = ["até 500", "500 a 1.000", "1.000 a 2.000", "2.000 a 4.000", "4.000 a 8.000", "mais de 8.000"]; n = np.bincount(np.searchsorted(CORTES, np.array(list(m.values()))), minlength=6); ax.legend([Patch(color=c) for c in RAMPA], [f"{r}  ({br(k)} cidades)" for r, k in zip(R, n)], title="R$ por morador em 2025", loc="lower left", frameon=False, fontsize=9.5, title_fontsize=10, alignment="left")
    _fim(fig, "r3_mapa_fpm_por_morador", "O FPM por morador varia muito de uma cidade para a vizinha", "Quanto mais escuro, mais dinheiro por morador. Área grande não quer dizer mais gente.", "Tesouro Nacional e IBGE", .93)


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
        q = t[t.etapa == et].set_index("especificacao").loc[e]; eixo.axvline(0, color=TINTA, lw=.8); eixo.hlines(y, q.ic_inf, q.ic_sup, color=CLARO, lw=4); eixo.plot(q.efeito_10pct, y, "o", ms=8, color=AZUL, mec=FUNDO, mew=1.3); eixo.set_yticks(y, R); _limpo(eixo); eixo.set_xlim(-.05, .125); eixo.set_ylim(-.6, len(e) - .4); eixo.set_title(n, fontsize=10, loc="left", color=TINTA)
        for i, v, s in zip(y, q.efeito_10pct, q.ic_sup): eixo.annotate(("+" if v > 0 else "") + br(v, 3), (s, i), xytext=(6, 0), textcoords="offset points", va="center", fontsize=9)
    _fim(fig, "r6_ideb", "Nas escolas, o efeito do FPM não foi detectado no teste principal", "Mudança no Ideb (0 a 10) com 10% a mais de FPM, na mesma cidade. Faixa clara: intervalo de 95%. Alguns testes extras dão positivo.", "Inep, Tesouro Nacional e IBGE", .84)


def todas():
    from . import executivo_dados as ED, executivo_figuras as X, fase5_figuras as F5, fase6_figuras as F6
    P = (fatias, regra, todas_as_cidades, mapa, tempo, dependencia, ideb); [f() for f in P]; n = ED.numeros()
    with escuro(): [f() for f in P]; [f(n) for f in (X.fpm_e_pobreza, X.porte, X.efeito, X.regras, X.economia)]; F5.top20(); F6.acumulo()
