"""Gráficos da Fase II (PNG, tema claro)."""
from __future__ import annotations
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from . import config, fpm
from .fase2_cenarios import NOMES

FIG = config.ROOT / "relatorios" / "fase2" / "figuras"
AZUL, LARANJA, AGUA, TINTA, CINZA, GRADE = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 10, "axes.edgecolor": GRADE, "axes.labelcolor": CINZA, "xtick.color": CINZA, "ytick.color": CINZA,
                     "text.color": TINTA, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "axes.grid": True, "grid.color": GRADE, "grid.linewidth": .7,
                     "axes.axisbelow": True, "figure.facecolor": "white", "xtick.major.size": 0, "ytick.major.size": 0})
br = lambda x, d=0: f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")
mil = FuncFormatter(lambda x, _: br(x))


def _fim(fig, nome, titulo, sub, fonte, topo=.86):
    fig.text(.01, .985, titulo, fontsize=13, fontweight="bold", va="top"); fig.text(.01, .925, sub, fontsize=9.5, color=CINZA, va="top")
    fig.text(.01, .008, fonte, fontsize=7.5, color=CINZA); fig.tight_layout(rect=(0, .035, 1, topo)); FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{nome}.png", dpi=170); plt.close(fig)


def _barh(ax, nomes, v, cor, fmt, titulo):
    y = np.arange(len(nomes))[::-1]; ax.barh(y, v, .62, color=cor); ax.set_yticks(y, nomes); ax.grid(axis="y", visible=False); ax.set_xticks([]); ax.spines["bottom"].set_visible(False); ax.grid(False)
    for i, x in zip(y, v): ax.text(x + np.nanmax(np.abs(v)) * .015, i, fmt(x), va="center", fontsize=9, color=TINTA)
    ax.set_xlim(0, np.nanmax(v) * 1.2); ax.set_title(titulo, fontsize=10, loc="left", color=TINTA)


def todas(c, k, q1f, q5t, q4t, q6f, cen_faixa, q3uf, d, s):
    fx = q1f.faixa.astype(str).tolist(); src = "Fontes: Tesouro Nacional (FPM creditado e DCA/SICONFI), IBGE. Mediana dos municípios, média 2019-2025 sem 2023, R$ de 2025. Elaboração: Projeto Federa."
    fig, ax = plt.subplots(1, 3, figsize=(12, 4.6), gridspec_kw={"width_ratios": [1.25, 1, 1]})
    _barh(ax[0], fx, q1f.fpm_pc_mediana.values, AZUL, br, "FPM por habitante (R$ por ano)")
    _barh(ax[1], fx, q1f.receita_corrente_pc_mediana.values, AZUL, br, "Receita corrente por habitante (R$ por ano)")
    _barh(ax[2], fx, 100 * q1f.pobreza_mediana.values, AZUL, lambda x: br(x) + "%", "Moradores com até 1/2 salário mínimo")
    for a in ax[1:]: a.set_yticklabels([])
    _fim(fig, "f1_fpm_receita_pobreza", "O FPM por habitante cai com o porte; a pobreza é maior na faixa do meio", "Municípios por faixa de população em 2025", src)

    x = k[(k.ano == 2025) & (k.coef_regra < 3.8) & (k.situacao != "reserva (não comparável)")]
    fig, ax = plt.subplots(figsize=(10, 5.2)); prot = x.situacao.str.startswith("acima")
    ax.scatter(x["pop"][~prot], x.coef_implicito[~prot], s=9, color=AZUL, alpha=.55, lw=0, label="Pago igual à regra da faixa")
    ax.scatter(x["pop"][prot], x.coef_implicito[prot], s=11, color=LARANJA, alpha=.75, lw=0, label="Pago acima da regra (proteção legal ou decisão judicial)")
    ax.set_xscale("log"); ax.set_xticks([2000, 5000, 10188, 16980, 30564, 50940, 101880, 142632]); ax.xaxis.set_major_formatter(mil); ax.minorticks_off(); ax.set_ylim(0.4, 4.6)
    ax.set_xlabel("População usada pelo TCU para 2025 (escala logarítmica)"); ax.set_ylabel("Coeficiente implícito no valor pago"); ax.legend(frameon=False, loc="upper left")
    _fim(fig, "f2_degraus_coeficiente", "O valor pago reproduz a escada da lei, e as proteções criam uma segunda camada", f"Interior, 2025: {len(x):,} municípios, sem os da Reserva".replace(",", "."), "Fontes: Tesouro Nacional (FPM por município) e IBGE (estimativa 2024 enviada ao TCU). Coeficiente implícito = valor creditado ÷ cota de coeficiente 1,0 no Estado.")

    d2 = d[~d.capital & d.tcu_pop.notna()]; fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.scatter(d2.tcu_pop, d2.fpm_atual / d2.tcu_pop, s=8, color=AZUL, alpha=.45, lw=0)
    for L in fpm.LIMIARES[:6]: ax.axvline(L, color=CINZA, lw=.6, ls=(0, (3, 3)))
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xticks([1000, 2000, 5000, 10188, 16980, 30564, 50940, 101880, 500000]); ax.set_yticks([200, 500, 1000, 2000, 5000, 10000, 20000]); ax.xaxis.set_major_formatter(mil); ax.yaxis.set_major_formatter(mil); ax.minorticks_off()
    ax.set_xlabel("População usada pelo TCU para 2025 (escala logarítmica)"); ax.set_ylabel("FPM por habitante em 2025, R$ (escala logarítmica)")
    _fim(fig, "f3_fpm_por_habitante_dispersao", "Dentro de cada faixa o valor por habitante cai; em cada limite ele salta", "Municípios do interior, 2025. Linhas tracejadas: seis primeiros limites de faixa", "Fontes: Tesouro Nacional (FPM por município) e IBGE.")

    fig, ax = plt.subplots(figsize=(10, 5.4)); y = np.arange(len(q5t))[::-1]; h = .25
    for j, (col, cor, n) in enumerate((("populacao_pct", AZUL, "População"), ("fpm_pct", LARANJA, "FPM"), ("receita_propria_pct", AGUA, "Receita tributária própria"))):
        ax.barh(y + (1 - j) * (h + .02), q5t[col], h, color=cor, label=n)
        for a, b_ in zip(y, q5t[col]): ax.text(b_ + .4, a + (1 - j) * (h + .02), br(b_, 1) + "%", va="center", fontsize=8)
    ax.set_yticks(y, q5t.faixa); ax.grid(False); ax.set_xticks([]); ax.spines["bottom"].set_visible(False); ax.legend(frameon=False, loc="upper right")
    _fim(fig, "f4_concentracao", "Cidades de até 5 mil habitantes: 2% da população e 10% do FPM", "Participação de cada faixa no total nacional, 2025", "Fontes: Tesouro Nacional (FPM e DCA/SICONFI) e IBGE. Receita própria: municípios com DCA válida em 2025.")

    q = q4t[q4t.faixa != "Brasil"]; fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
    _barh(ax[0], q.faixa.tolist(), 100 * q.fpm_sobre_receita.values, AZUL, lambda v: br(v) + "%", "FPM bruto ÷ receita corrente")
    _barh(ax[1], q.faixa.tolist(), 100 * q.propria_sobre_receita.values, AZUL, lambda v: br(v) + "%", "Receita própria ÷ receita corrente"); ax[1].set_yticklabels([])
    _fim(fig, "f5_dependencia", "Quanto menor o município, maior a dependência do FPM", "Município mediano de cada faixa, 2019-2025", "Fonte: Tesouro Nacional (DCA/SICONFI), IBGE.")

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
    _barh(ax[0], q6f.faixa.astype(str).tolist(), q6f.admleg_pc_mediana.values, AZUL, br, "Administração + Legislativo por habitante (R$ por ano)")
    _barh(ax[1], q6f.faixa.astype(str).tolist(), 100 * q6f.admleg_sobre_despesa.values, AZUL, lambda v: br(v) + "%", "Parte da despesa total"); ax[1].set_yticklabels([])
    _fim(fig, "f6_custo_administrativo", "A máquina custa mais por habitante nos municípios pequenos", "Município mediano de cada faixa, média 2019-2025 sem 2023, R$ de 2025", "Fonte: Tesouro Nacional (DCA/SICONFI, funções 01 e 04), IBGE.")

    ordem = fx; fig, axs = plt.subplots(2, 4, figsize=(13, 7.2)); axs = axs.ravel()
    for a, n in zip(axs, s.columns):
        t = cen_faixa[cen_faixa.cenario == n].set_index("faixa").loc[ordem]; yy = np.arange(len(t))[::-1]; v = t.variacao_pct.values
        a.barh(yy, v, .62, color=np.where(v >= 0, AZUL, LARANJA)); a.axvline(0, color=CINZA, lw=.8); lim = np.abs(v).max()
        for i, z in zip(yy, v): a.text(z + (lim * .04 if z >= 0 else -lim * .04), i, ("+" if round(z, 0 if lim > 10 else 1) > 0 else "") + br(z, 0 if lim > 10 else 1).replace("-0,0", "0,0") + "%", va="center", ha="left" if z >= 0 else "right", fontsize=7.5)
        a.set_xlim(min(v.min() * 1.0, 0) - lim * .45, max(v.max(), 0) + lim * .45); a.set_yticks(yy, ordem if a in (axs[0], axs[4]) else [""] * len(yy)); a.grid(False); a.set_xticks([]); a.spines["bottom"].set_visible(False)
        import textwrap; a.set_title("\n".join(textwrap.wrap(NOMES[n], 34)), fontsize=9, loc="left", color=TINTA)
    axs[-1].axis("off"); axs[-1].text(0, .75, "Azul: a faixa ganha FPM.\nLaranja: a faixa perde FPM.\nCada quadro tem sua própria\nescala: leia os números.", fontsize=9, color=CINZA, va="top")
    _fim(fig, "f7_cenarios_por_faixa", "Mexer nos degraus muda pouco; trocar o critério muda quase tudo", "Variação do FPM total de cada faixa de população em relação a 2025. O total nacional é o mesmo em todos", "Fontes: Tesouro Nacional, IBGE. Simulação contábil do Projeto Federa.", topo=.88)

    fig, ax = plt.subplots(figsize=(9, 6.6)); u = q3uf.sort_values("cota_unitaria"); yy = np.arange(len(u)); ax.barh(yy, u.valor_coef_0_6 / 1e6, .62, color=AZUL); ax.set_yticks(yy, u.uf); ax.grid(False); ax.set_xticks([]); ax.spines["bottom"].set_visible(False)
    for i, v in zip(yy, u.valor_coef_0_6 / 1e6): ax.text(v + .15, i, br(v, 1), va="center", fontsize=8.5)
    _fim(fig, "f8_cota_por_estado", "A mesma cidade pequena recebe valores diferentes conforme o Estado", "FPM líquido de um município de até 10.188 habitantes (coeficiente 0,6) em 2025, R$ milhões", "Fonte: Tesouro Nacional (FPM por município), com a participação fixa dos Estados da LC 62/1989.", topo=.9)


def limites(pops):
    """Municípios por distância (em habitantes) ao limite de faixa mais próximo: Censo 2022 e estimativa de 2021."""
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True); L = np.array(fpm.LIMIARES); bins = np.arange(-1000, 1001, 100)
    for a, (n, t) in zip(ax, (("FPM 2022: estimativa 2021", "Estimativa de 2021 (usada no FPM de 2022)"), ("FPM 2024: Censo 2022", "Censo 2022 (usado no FPM de 2024)"))):
        e = np.concatenate([pops[n] - l for l in L]); e = e[(e > -1000) & (e <= 1000)]
        h, _ = np.histogram(e, bins=bins + 1); m = bins[:-1] + 50
        a.bar(m, h, 92, color=np.where(m > 0, LARANJA, AZUL)); a.axvline(0, color=CINZA, lw=.9); a.set_title(t, fontsize=10, loc="left"); a.set_xlabel("Distância até o limite de faixa (habitantes)"); a.xaxis.set_major_formatter(mil); a.grid(axis="x", visible=False)
    ax[0].set_ylabel("Municípios");
    _fim(fig, "f9_concentracao_nos_limites", "No Censo 2022, muitos municípios ficaram logo acima dos limites do FPM", "Municípios a até 1.000 habitantes de cada um dos 17 limites, somados. Azul: abaixo do limite. Laranja: acima", "Fonte: IBGE. O gráfico mostra o padrão e não a sua causa.")
