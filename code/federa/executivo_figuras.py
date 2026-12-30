"""Gráficos do relatório executivo (PNG, tema claro), no padrão visual das fases."""
from __future__ import annotations
import numpy as np
import matplotlib.pyplot as plt
from . import config, fase3_figuras as G3, executivo_dados as D, fase7_fpm as F
from .fase2_figuras import AZUL, LARANJA, CINZA, TINTA, br

FIG = config.ROOT / "relatorios" / "executivo" / "figuras"
CLARO = "#9cc3f2"
num = lambda v, d=0: br(0. if round(v, d) == 0 else v, d).replace("-", "−")
sinal = lambda v, d=0: ("+" if round(v, d) > 0 else "") + num(v, d)


def _fim(fig, nome, titulo, sub, fonte, topo=.86):
    G3.FIG = FIG
    fig.text(.01, .985, titulo, fontsize=11.5, fontweight="bold", va="top")
    fig.text(.01, .985 - .27 / fig.get_figheight(), sub, fontsize=8.8, color=CINZA, va="top")
    fig.text(.01, .012, fonte + " Elaboração: Projeto Federa.", fontsize=7.5, color=CINZA)
    fig.tight_layout(rect=(0, .05, 1, topo), w_pad=1.5)
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{nome}.png", dpi=170)
    plt.close(fig)


def _barras(ax, nomes, v, fmt, titulo, lim, cores=None):
    y = np.arange(len(nomes))[::-1]
    ax.barh(y, v, .62, color=cores or [AZUL if x >= 0 else LARANJA for x in v])
    ax.axvline(0, color=TINTA, lw=.8)
    ax.set_yticks(y, nomes); ax.set_xticks([]); ax.grid(False); ax.spines["bottom"].set_visible(False)
    ax.set_xlim(*lim); ax.set_title(titulo, fontsize=10, loc="left", color=TINTA)
    w = lim[1] - lim[0]
    for i, x in zip(y, v):
        ax.text(x + (.015 if x >= 0 else -.015) * w, i, fmt(x), va="center", ha="left" if x >= 0 else "right", fontsize=9.5)


def _pontos(ax, nomes, v, lo, hi, fmt, titulo, lim):
    y = np.arange(len(nomes))[::-1]
    ax.axvline(0, color=TINTA, lw=.8); ax.hlines(y, lo, hi, color=CLARO, lw=4)
    ax.plot(v, y, "o", ms=8, color=AZUL, mec="white", mew=1.2)
    for i, x, l, h in zip(y, v, lo, hi):
        e = h < 0                                                    # intervalo todo negativo: rótulo à esquerda, longe da linha do zero
        ax.annotate(fmt(x), (l if e else h, i), xytext=(-7 if e else 7, 0), textcoords="offset points", va="center", ha="right" if e else "left", fontsize=9.5)
    ax.set_yticks(y, nomes); ax.set_xticks([]); ax.grid(False); ax.spines["bottom"].set_visible(False)
    ax.set_xlim(*lim); ax.set_ylim(-.6, len(nomes) - .4); ax.set_title(titulo, fontsize=10, loc="left", color=TINTA)


def fpm_e_pobreza(n):
    f = n.f; fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.75), sharey=True)
    _barras(ax[0], D.FAIXAS, f.fpm_hab.values, br, "FPM por morador em 2025 (R$)", (0, 5500))
    _barras(ax[1], D.FAIXAS, f.pobreza_pct.values, lambda x: br(x) + "%", "Moradores com até 1/2 salário mínimo por pessoa", (0, 60))
    _fim(fig, "e1_fpm_e_pobreza", "O FPM por morador é maior nas menores cidades; a pobreza é maior nas do meio",
         "Municípios por número de habitantes. Pobreza: município mediano de cada faixa, Censo 2022.", "Fontes: Tesouro Nacional e IBGE.")


def porte(n):
    p = n.p; nomes = [i if i != "20 a 50 mil" else "20 a 50 mil (referência)" for i in p.index]; fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.45), sharey=True)
    _barras(ax[0], nomes, p.dif_pct.values, lambda x: sinal(x) + "%", "Gasto por morador para os\nmesmos resultados", (-30, 112), [AZUL] * len(p))
    _pontos(ax[1], nomes, p.serv_dif.values, p.serv_ic_inf.values, p.serv_ic_sup.values, lambda x: sinal(x, 1), "Nota dos serviços municipais com\no mesmo gasto (pontos, de 0 a 100)", (-4.6, 2.2))
    _fim(fig, "e2_porte", "Cidade pequena gasta mais por morador; com gasto igual, não se detecta entrega menor",
         "Diferença para as cidades de 20 a 50 mil, com condições sociais e Estado iguais. Faixa clara: intervalo de 95%.", "Fontes: Tesouro Nacional, IBGE, IPS Brasil 2026. Associação, não causa.", .85)


def efeito(n):
    x = lambda e, v: n.esp(e, v); V, P = "Versão auditada: 2014 a 2022", "Efeito fixo por cidade e período (só dentro dos períodos)"; L = [("Receita: 2014 a 2022", x(V, "l_rec")), ("Receita: dentro dos períodos", x(P, "l_rec")), ("Despesa: 2014 a 2022", x(V, "l_desp")), ("Despesa: dentro dos períodos", x(P, "l_desp")), ("Despesa: só 2014 a 2018", x("Só 2014 a 2018", "l_desp")), ("Despesa: só 2019 a 2022", x("Só 2019 a 2022", "l_desp")), ("Despesa: reta própria", x("Reta própria de cada cidade", "l_desp"))]; i = n.ips
    fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.7), gridspec_kw={"width_ratios": [1.5, 1]})
    _pontos(ax[0], [a for a, _ in L], np.array([r.efeito_10pct for _, r in L]), np.array([r.ic_inf for _, r in L]), np.array([r.ic_sup for _, r in L]), lambda v: sinal(v, 1) + "%", "Contas da prefeitura, por morador", (-.8, 4.9))
    _pontos(ax[1], ["Nota do IPS 2026"], [i.efeito_10pct], [i.ic_inf], [i.ic_sup], lambda v: sinal(v, 2) + "", "Progresso social (pontos)", (-.35, .85))
    _fim(fig, "e3_efeito_do_fpm", "FPM a mais eleva a receita; quanto o gasto sobe depende do modelo",
         "10% a mais de FPM, cidades de 8,5 a 61 mil habitantes. Faixa clara: intervalo de 95%. Melhora no IPS não detectada.", "Fontes: Tesouro Nacional (contas de 2014 a 2022), IBGE, IPS Brasil 2026.", .85)


def regras(n):
    t = D.ler(7, "fpm_por_faixa").pivot(index="faixa", columns="cenario", values="variacao_pct").loc[D.FAIXAS]; fig, ax = plt.subplots(1, 3, figsize=(8.4, 3.95), sharey=True)
    for a, (k, nome) in zip(ax, (("P1_por_habitante", "Valor igual por habitante"), ("P2_necessidades", "População, pobreza\ne necessidades"), ("P2b_com_escala", "O mesmo, com todo o\ncusto extra das pequenas"))):
        _barras(a, D.FAIXAS, t[F.NOMES[k]].values, lambda x: sinal(x) + "%", nome, (-215, 340))
    _fim(fig, "e4_outras_regras", "Se o FPM seguisse população ou necessidade, as cidades de até 5 mil receberiam bem menos",
         "Variação do FPM de cada faixa em relação a 2025, em três regras simuladas. O total do fundo não muda.", "Fontes: Tesouro Nacional, IBGE. Simulação hipotética.", .87)


def economia(n):
    m = lambda k: n.met.central[k]; L = [("Teórica, todas as áreas", m("Economia contábil teórica")), ("Condicionada à receita", m("Economia condicionada à receita")), ("10º ano, serviços\nsem mudança", m("Realizável no 10º ano, serviços fixos")), ("10º ano, serviços\npela curva", m("Realizável no 10º ano, serviços pela curva com receita"))]
    s = n.vp[n.vp.camara == "Câmara desde o 1º ano"]; fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.2)); _barras(ax[0], [x for x, _ in L], [x for _, x in L], lambda x: br(x, 1), "Fundir as cidades de até 5 mil:\nR$ bilhões por ano", (0, 22), [CLARO, AZUL, AZUL, AZUL])
    t = s[s.servicos.str.startswith("+") | (s.servicos == "não mudam")]; v = t.valor_presente_5pct_bi.values; _pontos(ax[1], ["Serviços " + ("sem mudança" if k == "não mudam" else k.replace("+", "+ ")) for k in t.servicos], v, v, v, lambda x: sinal(x), "Soma de 20 anos em valor presente,\n5% ao ano (R$ bilhões)", (-46, 42))
    _fim(fig, "e5_economia", "A economia de fundir cidades depende do que acontece com os serviços", "Cenários condicionais, em reais de 2025. Nenhum é previsão.", "Fontes: Tesouro Nacional, IBGE. Suposições sobre servidores, serviços e transição.", .82)


def todas(n):
    fpm_e_pobreza(n); porte(n); efeito(n); regras(n); economia(n)
