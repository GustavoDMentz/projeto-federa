"""Gráficos da Fase VI (PNG, tema claro)."""
from __future__ import annotations
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from . import config, fase3_figuras as G3, fase6_dados as D
from .fase2_figuras import AZUL, LARANJA, CINZA, TINTA, br

FIG = config.ROOT / "relatorios" / "fase6" / "figuras"
SRC = "Fontes: IBGE (contagens, censos e estimativas enviadas ao TCU), Tesouro Nacional (FPM e DCA/SICONFI), IPS Brasil 2026. Elaboração: Projeto Federa."
sinal = lambda v, d=1: ("+" if round(v, d) > 0 else "") + br(v, d)


def _fim(fig, *a, **k):
    for x in fig.axes:                                                          # vírgula decimal nos eixos numéricos
        for e in (x.xaxis, x.yaxis):
            if type(e.get_major_locator()).__name__ in ("AutoLocator", "MaxNLocator"): e.set_major_formatter(FuncFormatter(lambda v, _: f"{round(v, 3):g}".replace(".", ",").replace("-", "−")))
    G3.FIG = FIG; k.setdefault("rodape", SRC); G3._fim(fig, *a, **k)


def acumulo():
    P = D.ler("populacoes_referencia"); fig, ax = plt.subplots(1, 2, figsize=(12, 4.8)); b = np.arange(-.10, .1001, .01)
    for a, (t, anos) in zip(ax, (("Contagem de 2007 e Censos de 2010 e 2022", [2007, 2010, 2022.5]), ("Estimativas do IBGE, 2013 a 2021", range(2013, 2022)))):
        x = D.limite_proximo(P[P.ano_pop.isin(list(anos))]["pop"])[1]; n, _ = np.histogram(x, b); n = n / len(list(anos)); c = 100 * (b[:-1] + b[1:]) / 2
        a.bar(c, n, .86, color=[AZUL if v < 0 else LARANJA for v in c]); a.axvline(0, color=TINTA, lw=1); a.set_title(t, fontsize=10.5, loc="left", color=TINTA); a.set_xlabel("Distância da população ao limite (%)"); a.set_ylim(0, 290); a.grid(axis="x", visible=False)
        for i in (9, 10): a.text(c[i], n[i] + 5, br(n[i]), ha="center", fontsize=9)
    ax[0].set_ylabel("Municípios por ano"); ax[1].legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in (AZUL, LARANJA)], ["Abaixo do limite", "Acima do limite"], frameon=False, loc="upper right", fontsize=9)
    _fim(fig, "f1_acumulo_nos_limites", "Quando o IBGE conta, faltam cidades logo abaixo do limite e sobram logo acima; quando estima, não", "Municípios por distância ao limite do FPM mais próximo, quinze primeiros limites, média por ano. Barras de 1 ponto percentual.", topo=.86)


def previa():
    q = D.ler("previa_final_resumo"); fig, ax = plt.subplots(figsize=(10, 4.9)); x = np.arange(len(q)); ax.bar(x - .2, q.subiram_pct, .38, color=LARANJA, label="Subiram de faixa"); ax.bar(x + .2, q.cairam_pct, .38, color=AZUL, label="Caíram de faixa")
    for i, a, b in zip(x, q.subiram_pct, q.cairam_pct):
        if a >= 3: ax.text(i - .2, a + 1, br(a) + "%", ha="center", fontsize=9)
        if b >= 3: ax.text(i + .2, b + 1, br(b) + "%", ha="center", fontsize=9)
    ax.axvline(4.5, color=TINTA, lw=1, ls=":"); ax.set_xticks(x, [s.replace("% ", "%\n") for s in q.posicao.astype(str)], fontsize=8.5); ax.set_yticks([]); ax.grid(False); ax.spines["bottom"].set_visible(False); ax.legend(frameon=False, loc="upper right"); ax.set_xlabel("Posição na prévia, de dezembro de 2022")
    _fim(fig, "f2_previa_e_final", "Entre a prévia e o resultado final do Censo 2022, dois terços das cidades quase no limite o cruzaram", "Municípios que mudaram de faixa do FPM entre a prévia (25/12/2022) e o resultado final (junho de 2023).", topo=.87)


def transicao():
    t = D.ler("regras_transicao"); p = D.ler("persistencia_do_salto"); fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw=dict(width_ratios=[1.6, 1])); a = ax[0]; x = np.arange(len(t)); a.plot(x, t.salto_lei_pct, color=CINZA, lw=1.5, ls="--", label="Salto previsto na faixa"); a.vlines(x, t.ic_inf, t.ic_sup, color=AZUL, lw=2, alpha=.5); a.plot(x, t.salto_pago_pct, "o", color=AZUL, ms=7, mec="white", label="Salto pago")
    a.set_xticks(x, t.ano.astype(int), rotation=45); a.set_ylim(0, 24); a.set_ylabel("%"); a.grid(axis="x", visible=False); a.legend(frameon=False, loc="lower left"); a.set_title("Aumento do FPM ao passar de um limite", fontsize=10.5, loc="left", color=TINTA)
    b = ax[1]; v = 100 * (np.exp(p[["efeito_corrigido", "ic_inf", "ic_sup"]]) - 1); b.vlines(p.anos_depois, v.ic_inf, v.ic_sup, color=AZUL, lw=2, alpha=.5); b.plot(p.anos_depois, v.efeito_corrigido, "o", color=AZUL, ms=7, mec="white"); b.axhline(0, color=CINZA, lw=.8); b.set_xlabel("Anos depois"); b.set_ylim(-3, 24); b.grid(axis="x", visible=False); b.set_title("Quanto do salto resta nos anos seguintes", fontsize=10.5, loc="left", color=TINTA)
    for i, y in zip(p.anos_depois[:3], v.ic_sup[:3]): b.text(i, y + .8, br(v.efeito_corrigido[i]) + "%", ha="center", fontsize=9)
    _fim(fig, "f3_transicao_e_duracao", "A lei de 2019 cortou o salto pela metade, e a diferença entre vizinhos do limite dura pouco", "Esquerda: exercícios do FPM, sem 2023, que teve duas regras. Direita: cidades perto do limite nos exercícios de 2014 a 2019. Traço: IC 95%.", topo=.86)


def salto():
    from .fase6_analises import amostra
    from .fase6_rdd import controles, PRE
    f, s = amostra(D.ler("base_fiscal")), amostra(D.ler("base_social")); fig, ax = plt.subplots(1, 4, figsize=(13, 4.3))
    for a, (d, y, t, pct) in zip(ax, ((f, "l_fpm", "FPM por habitante (%)", 1), (f, "l_rec", "Receita corrente por habitante (%)", 1), (f, "pct_admleg", "Administração e Legislativo\n(p.p. da despesa)", 0), (s, "ips", "IPS 2026 (pontos)", 0))):
        q = d[d.dist.abs() <= .06]; C = controles(q, PRE); C = C[[c for c in C if not c.startswith("i")]]; ok = C.notna().all(axis=1) & np.isfinite(q[y]); q, C = q[ok], C[ok]; X = np.column_stack([np.ones(len(q)), C, q.acima, q.dist, q.dist * q.acima]); b = np.linalg.lstsq(X, q[y].values, rcond=None)[0]; r = q[y].values - X[:, :-3] @ b[:-3]; r = r - r[q.dist.values <= 0].mean(); u = 100 if pct else 1
        g = pd.DataFrame(dict(r=r * u, d=100 * q.dist.values)); g["b"] = np.floor(g.d) + .5; m = g.groupby("b").r.mean(); a.plot(m.index, m.values, "o", color=AZUL, ms=6, mec="white")
        for l, h in ((-6, 0), (0, 6)): k = g[(g.d > l) & (g.d <= h)]; c = np.polyfit(k.d, k.r, 1); a.plot([l, h], np.polyval(c, [l, h]), color=LARANJA, lw=2)
        a.axvline(0, color=CINZA, lw=1, ls=":"); a.set_title(t, fontsize=10, loc="left", color=TINTA); a.set_xlabel("Distância ao limite (%)"); a.grid(axis="x", visible=False); a.set_ylim(*{"l_fpm": (-16, 16), "l_rec": (-16, 16), "pct_admleg": (-2.5, 2.5), "ips": (-2.5, 2.5)}[y])
    _fim(fig, "f4_salto_no_limite", "FPM e receita saltam no limite; na fatia da administração e no IPS, nenhum salto foi detectado", "Diferença em relação à média das cidades logo abaixo, já descontados Estado, ano, limite e condições de 2010. Pontos: médias a cada 1%. Linhas: tendência de cada lado.", topo=.83)


def efeitos():
    t = D.ler("serra_efeitos"); t = t[t.principal & (t.bloco != "anual")].set_index("variavel"); fig, ax = plt.subplots(1, 2, figsize=(13, 5.6)); A = ["l_rec", "l_propria", "l_transf_outras", "l_desp", "l_admleg", "l_saude", "l_educ", "l_urbano", "l_pessoal", "l_invest"]; B = ["ips", "ips_restrito", "servicos", "serv_saude", "serv_educacao", "serv_urbano", "alfabetizacao_2022", "agua_rede_2022", "esgoto_2022", "lixo_coletado_2022", "mort_inf", "prenatal"]
    n = {"l_transf_outras": "Outras transferências", "l_urbano": "Urbanismo, moradia,\nsaneamento e transporte"}
    for a, V, u, tt in ((ax[0], A, None, "Receitas e despesas por habitante (%)"), (ax[1], B, 1, "Resultados sociais (em desvios padrão; à direita é melhor)")):
        q = t.loc[V]; k = 100 if u is None else np.array([(-1 if v in D.MENOR_MELHOR else 1) for v in V]) / q.dp.values; e, l, h = q.efeito_10pct * k, q.ic_inf * k, q.ic_sup * k; l, h = np.minimum(l, h), np.maximum(l, h); y = np.arange(len(V))[::-1]
        c = [AZUL if (p < .05) else CINZA for p in q.p_holm]; a.hlines(y, l, h, color=c, lw=2.2, alpha=.55); a.scatter(e, y, s=52, color=c, edgecolor="white", zorder=3); a.axvline(0, color=TINTA, lw=.9); a.set_yticks(y, [n.get(v, x.replace(", 2022 a 2024 (por mil)", "").replace(", 2022 a 2024 (%)", "").replace(", 2022 (%)", "")) for v, x in zip(V, q.nome)]); a.grid(axis="y", visible=False); a.set_title(tt, fontsize=10.5, loc="left", color=TINTA)
        for i, v, hh in zip(y, e, h): a.annotate(sinal(v, 1 if u is None else 2).replace("-0,00", "0,00").replace("-", "−"), (hh, i), xytext=(5, 0), textcoords="offset points", va="center", fontsize=8.5)
    ax[1].set_xlim(-.2, .28); ax[0].legend([plt.Line2D([], [], marker="o", color=c, lw=2) for c in (AZUL, CINZA)], ["Distinto de zero após corrigir por vários testes", "Não se distingue de zero após a correção"], frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(.4, -.07), ncol=2)
    _fim(fig, "f5_efeito_de_10pct", "Com 10% a mais de FPM, a receita sobe e o gasto também, em grau incerto; melhora social não foi detectada", "Desenho complementar (dentes de serra), 8,5 a 61 mil habitantes. Traço: IC 95%. Contas de 2014 a 2022; resultados sociais de 2022 a 2025 com FPM de 2014 a 2022.", topo=.88)


def falsos():
    t = D.ler("limites_falsos_serra"); fig, ax = plt.subplots(1, 4, figsize=(13, 4.1))
    for a, (b, v, n, u) in zip(ax, (("fiscal, mesma cidade", "l_rec", "Receita, mesma cidade (%)", 100), ("fiscal, mesma cidade", "l_desp", "Despesa, mesma cidade (%)", 100), ("fiscal", "l_desp", "Despesa, dentes de serra (%)", 100), ("social", "ips", "IPS 2026, dentes de serra (pontos)", 1))):
        q = t[(t.variavel == v) & (t.bloco == b)].sort_values("deslocamento_pct"); a.plot(q.deslocamento_pct, u * q.efeito_10pct, color=CINZA, lw=2); z = q.iloc[(q.deslocamento_pct.abs()).argmin()]; a.plot(0, u * z.efeito_10pct, "o", color=LARANJA, ms=9, mec="white"); a.axhline(0, color=TINTA, lw=.8); a.axvline(0, color=CINZA, lw=.8, ls=":"); a.set_title(n, fontsize=10, loc="left", color=TINTA); a.set_xlabel("Deslocamento dos limites (%)"); a.grid(axis="x", visible=False)
    _fim(fig, "f6_limites_falsos", "Receita e despesa respondem mais aos limites verdadeiros do que a qualquer limite inventado", "Associação de cada resultado com os degraus do FPM quando todos os limites são deslocados. Ponto laranja: limites da lei.", topo=.85)


def antes_depois():
    t = D.ler("comparacao_periodos").set_index(["periodo", "metodo", "variavel"]); M = [("salto", "Salto no limite"), ("dentes de serra", "Dentes de serra"), ("mesma cidade", "Mesma cidade")]; fig, ax = plt.subplots(1, 4, figsize=(13, 4.6), sharey=True)
    for a, (v, n, k, d) in zip(ax, (("l_rec", "Receita (%)", 100, 1), ("l_desp", "Despesa (%)", 100, 1), ("l_admleg", "Administração e\nLegislativo (%)", 100, 1), ("pct_admleg", "Fatia da administração\nna despesa (p.p.)", 1, 2))):
        for i, (m, _) in enumerate(M):
            for per, c, dy in (("2019 a 2022", CINZA, .16), ("2014 a 2022", AZUL, -.16)):
                f = k * (np.log(1.1) / t.loc[(per, m, "l_fpm")].estimativa if m == "salto" else 1); q = t.loc[(per, m, v)]; y = 2 - i + dy; a.hlines(y, q.ic_inf * f, q.ic_sup * f, color=c, lw=2.2, alpha=.6); a.plot(q.estimativa * f, y, "o", color=c, ms=7.5, mec="white"); a.annotate(sinal(q.estimativa * f, d).replace("-", "−"), (q.ic_sup * f, y), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8.5)
        a.axvline(0, color=TINTA, lw=.9); a.set_title(n, fontsize=10, loc="left", color=TINTA); a.grid(axis="y", visible=False); a.margins(x=.3); a.set_ylim(-.5, 2.5)
    ax[0].set_yticks([2, 1, 0], [n for _, n in M]); fig.legend([plt.Line2D([], [], marker="o", color=c, lw=2) for c in (CINZA, AZUL)], ["Versão 1, contas de 2019 a 2022", "Agora, contas de 2014 a 2022"], frameon=False, fontsize=9, loc="upper right", bbox_to_anchor=(.99, .95), ncol=2)
    _fim(fig, "f7_antes_e_depois", "A receita sobe em todos os períodos; na despesa, o conjunto dá mais do que cada período sozinho (seção 6)", "Efeito de 10% a mais de FPM. O salto no limite foi trazido para a mesma escala. Traço: IC 95%.", topo=.84)


def todas(): acumulo(); previa(); transicao(); salto(); efeitos(); falsos(); antes_depois()
