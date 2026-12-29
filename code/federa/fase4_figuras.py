"""Gráficos da Fase IV (PNG, tema claro)."""
from __future__ import annotations
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
from . import config, fase3_figuras as G3
from .fase2_figuras import AZUL, LARANJA, CINZA, TINTA, br
from .fase3_figuras import _pontos, sinal
from .fase3_modelos import FXN
from .fase4_dados import ler

FIG = config.ROOT / "relatorios" / "fase4" / "figuras"
CLARO, MEDIO = "#e6e6e6", "#bcd6f5"
CEN = {"gasto": "Sem ajuste (Fase III)", "ajustado: saúde, líquido, central": "Hospitais, só recurso próprio", "ajustado: saúde, bruto, central": "Hospitais, despesa inteira", "ajustado: saúde, bruto, destinos de baixa e média": "Hospitais, destinos de baixa e média complexidade",
       "ajustado: saúde, bruto, máximo": "Hospitais, com 45% das internações fora", "ajustado: educação básica": "Escolas", "ajustado: serviços urbanos (trabalhadores de fora, 1/3 do dia)": "Serviços urbanos", "ajustado: todos, bruto, central": "Tudo junto"}


def _fim(*a, **k): G3.FIG = FIG; G3._fim(*a, **k)


def mapa():
    d = ler("dependencia_saude").set_index("cod_ibge"); L = ler("matriz_saude_ensino_regic2018"); b = ler("base_regional").set_index("cod_ibge"); P, C = [], []
    cor = d.papel_saude.map(lambda p: MEDIO if p.startswith("dependente") else CLARO).to_dict()
    for f in json.loads((config.RAW / "ibge" / "malha" / "municipios_qualidade_minima.geojson").read_text())["features"]:
        g = f["geometry"]; c = cor.get(int(f["properties"]["codarea"]), CLARO)
        for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]): P.append(np.array(p[0])[:, :2]); C.append(c)
    fig, ax = plt.subplots(figsize=(9, 9)); ax.add_collection(PolyCollection(P, facecolors=C, edgecolors="white", linewidths=.12)); s = d[d.cod_destino_alta.notna()]; o, t = b.loc[s.index], b.reindex(s.cod_destino_alta.astype(int)); k = t.lon.notna().values
    ax.add_collection(LineCollection(np.stack([o[["lon", "lat"]].values[k], t[["lon", "lat"]].values[k]], 1), colors=AZUL, linewidths=.35, alpha=.35)); p = d[d.papel_saude == "polo regional"].sort_values("atracao_alta", ascending=False); q = b.loc[p.index]
    ax.scatter(q.lon, q.lat, s=p.atracao_alta / 1.4e4 + 5, color=LARANJA, edgecolor="white", linewidth=.7, zorder=3)
    desl = {"Recife": (9, -3), "Natal": (8, 0), "Salvador": (9, -4), "Goiânia": (-52, -14)}
    for c in p.index[:14]:
        n = p.municipio[c]; ax.annotate(n, (q.lon[c], q.lat[c]), xytext=desl.get(n, (7, 7)), textcoords="offset points", fontsize=8.5, zorder=4, bbox=dict(fc="white", ec="none", alpha=.75, pad=.8))
    ax.set_xlim(-74.5, -33); ax.set_ylim(-34, 5.6); ax.set_aspect(1.03); ax.axis("off")
    h = [plt.Line2D([], [], marker="s", ls="", ms=9, color=MEDIO), plt.Line2D([], [], marker="s", ls="", ms=9, color="#dcdcdc"), plt.Line2D([], [], color=AZUL, lw=1.2), plt.Line2D([], [], marker="o", ls="", ms=9, color=LARANJA)]
    ax.legend(h, ["Sem parto hospitalar pelo SUS\n(e pouco procurada por outras cidades)", "Demais cidades", "Principal destino em alta complexidade", "Polo regional (área = população que o procura)"], loc="lower left", frameon=False, fontsize=9)
    _fim(fig, "mapa_alta_complexidade", "Poucas cidades atendem a maior parte do país em alta complexidade", f"{int((d.cod_destino_alta.notna()).sum()):,} cidades de origem, {len(p)} polos regionais. REGIC 2018, respostas de informantes, inclui serviço público e particular.".replace(",", ".", 1), topo=.91, rodape="Fontes: IBGE (REGIC 2018, MUNIC 2021, malha municipal). Elaboração: Projeto Federa.")


def dependencia():
    r = ler("resumo_faixas").set_index("faixa").loc[FXN]; fig, ax = plt.subplots(1, 3, figsize=(11.5, 4.2), sharey=True); y = np.arange(len(FXN))[::-1]
    for a, c, t in zip(ax, ("pct_sem_parto_sus", "pct_superior_fora_2022", "pct_trabalha_fora_2022"), ("% das cidades sem parto\nhospitalar pelo SUS (2021)", "% dos universitários que\nestudam em outra cidade (2022)", "% dos ocupados que trabalham\nem outra cidade (2022)")):
        a.barh(y, r[c], .62, color=AZUL); a.set_yticks(y, FXN); a.set_xticks([]); a.grid(False); a.spines["bottom"].set_visible(False); a.set_xlim(0, r[c].max() * 1.25); a.set_title(t, fontsize=10, loc="left", color=TINTA)
        for i, v in zip(y, r[c]): a.text(v + r[c].max() * .02, i, br(v), va="center", fontsize=9)
    _fim(fig, "dependencia_por_porte", "A dependência de outras cidades cai com o porte em saúde e ensino superior; no trabalho, não", "Municípios por faixa de habitantes. Cada painel tem a sua escala.", topo=.86, rodape="Fontes: IBGE (MUNIC 2021, Censo 2022). Elaboração: Projeto Federa.")


def custo():
    c = ler("custo_porte_ajustado"); c = c[c.faixa == "até 5 mil"].set_index("despesa").loc[list(CEN)]; fig, ax = plt.subplots(figsize=(9.5, 4.6)); n = list(CEN.values()); cor = [CINZA] + [AZUL] * (len(n) - 1); y = np.arange(len(n))[::-1]
    ax.hlines(y, c.ic_inf, c.ic_sup, color=cor, lw=2, alpha=.5); ax.scatter(c.dif_pct, y, s=52, color=cor, edgecolor="white", zorder=3)
    for i, v, h in zip(y, c.dif_pct, c.ic_sup): ax.annotate(sinal(0, "%")(v), (h, i), xytext=(6, 0), textcoords="offset points", va="center", fontsize=9)
    ax.axvline(c.dif_pct.iloc[0], color=CINZA, lw=.8, ls=":"); ax.set_yticks(y, n); ax.set_xlim(0, 108); ax.grid(axis="y", visible=False); ax.set_xlabel("Gasto a mais por habitante, com os mesmos resultados, ambiente e Estado (%)")
    _fim(fig, "custo_porte_ajustado", "O gasto maior das cidades de até 5 mil habitantes não vem do atendimento regional", "Diferença para as cidades de 20 a 50 mil, depois de cobrar de cada cidade o que os seus moradores usam fora. IC de 95%.", rodape="Fontes: Tesouro (DCA 2019-2025), IBGE (REGIC 2018, MUNIC 2021, Censos). Elaboração: Projeto Federa.")


def polos():
    p = ler("polos_gasto").set_index("medida"); fig, ax = plt.subplots(figsize=(9.5, 3.9)); n = ["Hospitais e ambulatórios", "Repasses do SUS para especializada e do Estado", "Saúde sem esses repasses", "Educação (comparação)"]; q = p.loc[n]
    _pontos(ax, n, q.dif_reais_hab.values, q.ic_inf.values, q.ic_sup.values, AZUL, sinal(0)); ax.set_xlabel("Diferença dos polos para cidades parecidas, R$ de 2025 por morador ao ano")
    _fim(fig, "polos_gasto", "Os polos gastam mais com hospitais, e os repasses do SUS cobrem em média essa diferença", f"{int(p.polos.iloc[0])} polos regionais comparados a cidades do mesmo porte, Estado e condição social. IC de 95%. Associação, não causa.", topo=.84, rodape="Fontes: Tesouro (DCA 2019-2025), IBGE (REGIC 2018, Censos). Elaboração: Projeto Federa.")


CSIH = {"gasto": "Sem ajuste (Fase III)", "internações reais, líquido, principal": "Hospitais, só recurso próprio", "internações reais, bruto, principal": "Hospitais, despesa inteira", "internações reais, bruto, por número de internações": "Hospitais, por número de internações", "internações reais, bruto, todos os hospitais": "Hospitais, proporção de todos os da cidade",
        "internações reais, bruto, sem outros Estados": "Hospitais, sem os fluxos entre Estados", "tudo junto, internações reais": "Hospitais, escolas e serviços urbanos"}


def mapa_sih():
    d = ler("sih_municipios").set_index("cod_ibge"); b = ler("base_regional").set_index("cod_ibge"); P, C = [], []; cor = d.pct_fora.map(lambda v: MEDIO if v >= 80 else CLARO).to_dict()
    for f in json.loads((config.RAW / "ibge" / "malha" / "municipios_qualidade_minima.geojson").read_text())["features"]:
        g = f["geometry"]; c = cor.get(int(f["properties"]["codarea"]), CLARO)
        for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]): P.append(np.array(p[0])[:, :2]); C.append(c)
    fig, ax = plt.subplots(figsize=(9, 9)); ax.add_collection(PolyCollection(P, facecolors=C, edgecolors="white", linewidths=.12)); s = d[d.cod_principal.notna()]; o, t = b.reindex(s.index), b.reindex(s.cod_principal.astype(int)); k = t.lon.notna().values & o.lon.notna().values
    ax.add_collection(LineCollection(np.stack([o[["lon", "lat"]].values[k], t[["lon", "lat"]].values[k]], 1), colors=AZUL, linewidths=.35, alpha=.4)); p = d[d.papel_internacoes == "polo"].sort_values("recebe_de_fora", ascending=False); q = b.loc[p.index]
    ax.scatter(q.lon, q.lat, s=p.recebe_de_fora / 260 + 4, color=LARANJA, edgecolor="white", linewidth=.7, zorder=3)
    desl = {"Recife": (9, -3), "Natal": (8, 0), "Salvador": (9, -4), "Goiânia": (-52, -14), "João Pessoa": (9, 0), "Campina Grande do Sul": (9, 8), "Campo Largo": (-66, -4), "Belo Horizonte": (-18, 16), "Vitória": (10, -4)}
    for c in p.index[:12]:
        n = p.municipio[c]; ax.annotate(n, (q.lon[c], q.lat[c]), xytext=desl.get(n, (7, 7)), textcoords="offset points", fontsize=8.5, zorder=4, bbox=dict(fc="white", ec="none", alpha=.75, pad=.8))
    ax.set_xlim(-74.5, -33); ax.set_ylim(-34, 5.6); ax.set_aspect(1.03); ax.axis("off")
    h = [plt.Line2D([], [], marker="s", ls="", ms=9, color=MEDIO), plt.Line2D([], [], marker="s", ls="", ms=9, color="#dcdcdc"), plt.Line2D([], [], color=AZUL, lw=1.2), plt.Line2D([], [], marker="o", ls="", ms=9, color=LARANJA)]
    ax.legend(h, ["80% ou mais das internações em outra cidade", "Menos de 80%", "Principal destino de quem se interna fora", "Polo (área = internações de moradores de fora)"], loc="lower left", frameon=False, fontsize=9)
    _fim(fig, "mapa_internacoes_2024", "Para onde vão os pacientes que se internam fora da sua cidade", f"{len(p)} polos regionais. Internações pagas pelo SUS em 2024, por cidade de residência.", topo=.91, rodape="Fontes: Ministério da Saúde (SIH/SUS, TabNet), IBGE (malha municipal). Destinos em outro Estado são estimados. Elaboração: Projeto Federa.")


def fora_sih():
    r = ler("sih_faixas").set_index("faixa").loc[FXN]; fig, ax = plt.subplots(1, 3, figsize=(11.5, 4.2), sharey=True); y = np.arange(len(FXN))[::-1]
    for a, c, t in zip(ax, ("pct_fora", "pct_fora_alta", "pct_de_fora"), ("% das internações dos moradores\nfeitas em outra cidade", "% das de alta complexidade\nfeitas em outra cidade", "% das internações da cidade que\nsão de moradores de fora")):
        a.barh(y, r[c], .62, color=AZUL); a.set_yticks(y, FXN); a.set_xticks([]); a.grid(False); a.spines["bottom"].set_visible(False); a.set_xlim(0, 118); a.set_title(t, fontsize=10, loc="left", color=TINTA)
        for i, v in zip(y, r[c]): a.text(v + 2, i, br(v), va="center", fontsize=9)
    _fim(fig, "internacoes_por_porte", "Quanto menor a cidade, mais os moradores se internam em outra", "Internações pagas pelo SUS em 2024, por faixa de habitantes.", topo=.86, rodape="Fonte: Ministério da Saúde (SIH/SUS, TabNet). Elaboração: Projeto Federa.")


def custo_sih():
    c = ler("sih_custo_porte"); c = c[c.faixa == "até 5 mil"].set_index("despesa").loc[list(CSIH)]; fig, ax = plt.subplots(figsize=(9.5, 4.4)); n = list(CSIH.values()); cor = [CINZA] + [AZUL] * (len(n) - 1); y = np.arange(len(n))[::-1]
    ax.hlines(y, c.ic_inf, c.ic_sup, color=cor, lw=2, alpha=.5); ax.scatter(c.dif_pct, y, s=52, color=cor, edgecolor="white", zorder=3)
    for i, v, h in zip(y, c.dif_pct, c.ic_sup): ax.annotate(sinal(0, "%")(v), (h, i), xytext=(6, 0), textcoords="offset points", va="center", fontsize=9)
    ax.axvline(c.dif_pct.iloc[0], color=CINZA, lw=.8, ls=":"); ax.set_yticks(y, n); ax.set_xlim(0, c.ic_sup.max() * 1.12); ax.grid(axis="y", visible=False); ax.set_xlabel("Gasto a mais por habitante, com os mesmos resultados, ambiente e Estado (%)")
    _fim(fig, "custo_porte_internacoes", "Com as internações reais, o gasto maior das cidades de até 5 mil habitantes continua", "Diferença para as cidades de 20 a 50 mil, depois de cobrar de cada cidade o que os seus moradores usam fora. IC de 95%.", rodape="Fontes: Tesouro (DCA 2019-2025), Ministério da Saúde (SIH/SUS 2024), IBGE. Elaboração: Projeto Federa.")


def polos_sih():
    p = ler("sih_polos_gasto"); p = p[p.variavel == "polo"].set_index("medida"); fig, ax = plt.subplots(figsize=(9.5, 3.9)); n = ["Hospitais e ambulatórios", "Repasses do SUS para especializada e do Estado", "Saúde sem esses repasses", "Educação (comparação)"]; q = p.loc[n]
    _pontos(ax, n, q.dif.values, q.ic_inf.values, q.ic_sup.values, AZUL, sinal(0)); ax.set_xlabel("Diferença dos polos para cidades parecidas, R$ de 2025 por morador ao ano")
    _fim(fig, "polos_gasto_internacoes", "Quanto os polos de internação gastam a mais que cidades parecidas", f"{int(p.polos.iloc[0])} polos definidos pelas internações reais. Mesmo porte, Estado e condição social. IC de 95%. Associação, não causa.", topo=.84, rodape="Fontes: Tesouro (DCA 2019-2025), Ministério da Saúde (SIH/SUS 2024), IBGE. Elaboração: Projeto Federa.")


def todas(): mapa(); dependencia(); custo(); polos(); mapa_sih(); fora_sih(); custo_sih(); polos_sih()
