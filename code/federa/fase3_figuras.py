"""Gráficos da Fase III (PNG, tema claro)."""
from __future__ import annotations
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.colors import LinearSegmentedColormap
from . import config
from .fase2_figuras import AZUL, LARANJA, CINZA, TINTA, GRADE, br, mil
from .fase3_dados import ler
from .fase3_modelos import FXN

FIG = config.ROOT / "relatorios" / "fase3" / "figuras"
SRC = "Fontes: IPS Brasil 2026, Tesouro Nacional (DCA/SICONFI 2019-2025), IBGE (Censos 2010 e 2022). Elaboração: Projeto Federa."
METODOS = {"dea_produto": "DEA: resultado", "dea_insumo": "DEA: gasto", "ordem_m": "Ordem-m", "sfa_sem_ambiente": "SFA sem ambiente", "sfa_producao": "SFA: resultado", "sfa_custo": "SFA: custo", "sfa_ips": "SFA: IPS sem sobreposição", "residuo_mqo": "Desvio da regressão"}


def _fim(fig, nome, titulo, sub, topo=.86, rodape=SRC):
    fig.text(.01, .985, titulo, fontsize=13, fontweight="bold", va="top"); fig.text(.01, .925, sub, fontsize=9.5, color=CINZA, va="top"); fig.text(.01, .008, rodape, fontsize=7.5, color=CINZA)
    fig.tight_layout(rect=(0, .035, 1, topo)); FIG.mkdir(parents=True, exist_ok=True); fig.savefig(FIG / f"{nome}.png", dpi=170); plt.close(fig)


def _pontos(ax, nomes, v, lo, hi, cor, fmt, desl=0., rot=None, texto=True):
    y = np.arange(len(nomes))[::-1] + desl; ax.hlines(y, lo, hi, color=cor, lw=2, alpha=.55); ax.plot(v, y, "o", ms=7, color=cor, mec="white", mew=1, label=rot); ax.axvline(0, color=CINZA, lw=.8); ax.grid(axis="y", visible=False)
    if texto:
        for i, a, h in zip(y, v, hi): ax.annotate(fmt(a), (h, i), xytext=(5, 0), textcoords="offset points", va="center", fontsize=8.5)
    ax.set_yticks(np.arange(len(nomes))[::-1], nomes)


sinal = lambda d=0, u="": (lambda x: ("+" if round(x, d) > 0 else "") + br(x, d).replace("-0,0" if d else "-0 ", "0,0" if d else "0 ") + u)


def todas():
    c = ler("custo_escala"); c = c[c.comparacao.str.contains("ambiente")].set_index("faixa").loc[FXN]; p = ler("porte_faixas"); p = p[p.comparacao == "com controles e mesmo gasto"]
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.9)); _pontos(ax[0], FXN, c.mqo_pct.values, c.ic_inf.values, c.ic_sup.values, AZUL, sinal(0, "%")); ax[0].set_title("Gasto por habitante para os mesmos resultados", fontsize=10, loc="left"); ax[0].set_xlabel("% em relação a 20 a 50 mil"); ax[0].set_xlim(-18, 105)
    for y, cor, r, d in (("servicos", AZUL, "Serviços municipais", .13), ("ips_restrito", LARANJA, "IPS sem sobreposição", -.13)): q = p[p.resultado == y].set_index("faixa").loc[FXN]; _pontos(ax[1], FXN, q.dif.values, q.ic_inf.values, q.ic_sup.values, cor, None, d, r, texto=False)
    ax[1].set_yticklabels([]); ax[1].set_title("Resultado com o mesmo gasto por habitante", fontsize=10, loc="left"); ax[1].set_xlabel("Pontos (escala de 0 a 100) em relação a 20 a 50 mil"); ax[1].legend(frameon=False, loc="upper left", fontsize=8.5)
    _fim(fig, "f1_porte_custo_e_resultado", "Cidade pequena gasta bem mais por habitante, com resultados parecidos; a causa não é identificável", "Diferença em relação aos municípios de 20 a 50 mil habitantes, com condições sociais e Estado iguais. Linha: intervalo de 95%")

    d = ler("decomposicao_sobreposicao").query("grupo=='índice'"); d = d[~d.resultado.str.contains("raros")]; fig, ax = plt.subplots(figsize=(10, 4.7)); _pontos(ax, [n[0].upper() + n[1:] for n in d.resultado], *(np.log(1.1) * d[k].values for k in ("coef_gasto", "ic_inf", "ic_sup")), AZUL, sinal(2)); ax.set_xlabel("Pontos de IPS associados a 10% mais gasto por habitante"); ax.set_xlim(-.06, .22); ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: br(v, 2).replace("-0,00", "0,00")))
    _fim(fig, "f2_sobreposicao", "A ligação entre gasto e IPS depende de dois indicadores de emprego", "Associação do gasto com o índice, conforme o que sai dele. Mesmos controles em todas as linhas. Linha: intervalo de 95%")

    g = ler("gam_curvas").query("variavel=='gasto'"); fig, ax = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True)
    for x, (y, t) in zip(ax, (("ips", "IPS publicado"), ("ips_restrito", "IPS sem sobreposição"), ("servicos", "Serviços municipais"))): q = g[g.resultado == y]; x.fill_between(q.x, q.ic_inf, q.ic_sup, color=AZUL, alpha=.18, lw=0); x.plot(q.x, q.efeito, color=AZUL, lw=2); x.axhline(0, color=CINZA, lw=.8); x.set_title(t, fontsize=10, loc="left"); x.set_xlabel("Gasto por habitante (R$ por ano)"); x.xaxis.set_major_formatter(mil); x.xaxis.set_major_locator(plt.MaxNLocator(5))
    ax[0].set_ylabel("Pontos em relação ao gasto mediano"); ax[0].yaxis.set_major_formatter(FuncFormatter(lambda v, _: br(v, 1)))
    _fim(fig, "f3_retorno_do_gasto", "Gastar mais só se associa a serviços melhores nos municípios que gastam menos", "Curva do modelo aditivo, com população, renda, pobreza, condições de 2010 e Estado mantidos. Faixa: intervalo de 95%")

    m = list(METODOS); C = ler("concordancia_metodos").pivot(index="metodo_1", columns="metodo_2", values="spearman").loc[m, m].values; fig, ax = plt.subplots(figsize=(9.6, 6.6)); ax.imshow(np.clip(C, 0, 1), cmap=LinearSegmentedColormap.from_list("a", ["#f4f8fd", AZUL, "#0d3f7a"]), vmin=0, vmax=1, aspect="auto"); n = list(METODOS.values())
    ax.set_xticks(range(len(m)), [x.replace(": ", ":\n").replace(" sem ", "\nsem ").replace(" da ", "\nda ") for x in n], fontsize=8.5); ax.set_yticks(range(len(m)), n); ax.grid(False); ax.set_xticks(np.arange(-.5, len(m)), minor=True); ax.set_yticks(np.arange(-.5, len(m)), minor=True); ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="minor", length=0); ax.spines["bottom"].set_visible(False)
    for i in range(len(m)):
        for j in range(len(m)): ax.text(j, i, br(C[i, j], 2).replace("-0,00", "0,00"), ha="center", va="center", fontsize=9, color="white" if C[i, j] > .45 else TINTA)
    _fim(fig, "f4_concordancia", "Os métodos ordenam os municípios de formas diferentes", "Correlação de postos (Spearman) entre as medidas. 1 = mesma ordem; 0 = ordens sem relação", topo=.9)

    E = ler("eficiencia_municipios"); fig, ax = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True)
    for x, (k, t) in zip(ax, (("dea_produto", "DEA (só a incerteza da fronteira)"), ("sfa_producao", "SFA, resultado"), ("sfa_custo", "SFA, custo"))): q = E.sort_values(k + "_pos"); s = lambda v: v.rolling(101, center=True, min_periods=30).median(); x.fill_between(q[k + "_pos"], s(q[k + "_pos_inf"]), s(q[k + "_pos_sup"]), color=AZUL, alpha=.22, lw=0); x.plot([0, 100], [0, 100], color=AZUL, lw=2); x.set_title(t, fontsize=10, loc="left"); x.set_xlabel("Posição estimada (percentil)")
    ax[0].set_ylabel("Onde a posição pode estar (percentil)")
    _fim(fig, "f5_estabilidade", "Posição individual quase não se sustenta quando o acaso entra na conta", "Intervalo de 95% da posição de cada município (mediana móvel). 100 = mais eficiente")

    e = ler("eficiencia_por_faixa"); fig, ax = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True)
    for x, (k, t) in zip(ax, (("dea_insumo", "DEA: gasto que bastaria (%)"), ("dea_produto", "DEA: resultado alcançado (%)"), ("sfa_custo", "SFA: custo, dado o porte (%)"))):
        q = e[e.metodo == k].set_index("faixa").loc[FXN]; y = np.arange(len(FXN))[::-1]; x.barh(y, 100 * q.media, .6, color=AZUL); x.set_yticks(y, FXN); x.grid(False); x.set_xticks([]); x.spines["bottom"].set_visible(False); x.set_xlim(0, 115); x.set_title(t, fontsize=10, loc="left")
        for i, v in zip(y, 100 * q.media): x.text(v + 1.5, i, br(v), va="center", fontsize=9)
    _fim(fig, "f6_eficiencia_por_porte", "A resposta sobre as pequenas muda com a pergunta que o método faz", "Eficiência média por faixa de população. 100% = melhor prática observada ou estimada")
