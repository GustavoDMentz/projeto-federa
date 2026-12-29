"""Testes do relatório executivo: refaz, a partir das tabelas por município, os números que o texto cita.
Uso: python3 -I code/tests/test_executivo.py"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from federa import config, executivo_dados as D, executivo_relatorio as T

n = D.numeros(); txt = T.texto(n); md = lambda f, k: D.ler(f, k)


def test_fpm():
    m = md(7, "fpm_municipios"); p = m[m.pop2025 <= 5000]; g = m[m.pop2025 > 5e5]
    assert abs(m.fpm_A_atual.sum() / 1e9 - 198.04) < .01 and len(p) == 1285
    assert f"{p.fpm_A_atual.sum() / p.pop2025.sum():.0f}" == "4636" and f"{g.fpm_A_atual.sum() / g.pop2025.sum():.0f}" == "312"
    assert abs(100 * p.pop2025.sum() / m.pop2025.sum() - 2.0) < .05 and abs(100 * p.fpm_A_atual.sum() / m.fpm_A_atual.sum() - 10.1) < .05
    q = m[m.quinto_de_pobreza.astype(str).str.startswith("5")]; assert round(100 * (q.fpm_P1_por_habitante.sum() / q.fpm_A_atual.sum() - 1)) == -37 and "perderia 37%" in txt
    for c in m.columns[m.columns.str.startswith("fpm_P")]: assert abs(m[c].sum() / m.fpm_A_atual.sum() - 1) < 1e-6, c      # nenhuma regra muda o total
    x = m[m.ano_dca.notna()]; assert (x.pct_receita_P2_necessidades < -20).sum() == 1355


def test_excedente_e_custo_fixo():
    m = md(7, "fpm_municipios"); p = m[m.pop2025 <= 5000]; exc = p.fpm_A_atual.sum() - p.pop2025.sum() * m.fpm_A_atual.sum() / m.pop2025.sum()
    assert [round(100 * f * 1e6 * len(p) / exc) for f in sorted(n.fx)] == [23, 30]


def test_internacoes():
    s = md(4, "sih_municipios"); p = s[s.pop_censo2022 <= 5000]; fora = lambda d: 100 * (1 - d.na_propria_cidade.sum() / d.internacoes_residentes.sum())
    assert round(fora(s)) == 36 and round(fora(p)) == 92 and round(n.aj.min()) == 87 and round(n.aj.max()) == 89


def test_rankings():
    q = md(5, "quadro_municipios"); t = q[(q.r1_posicao <= 20) & q.r3_posicao.notna()]; r = md(5, "ranking_3_nacional").set_index("cod_ibge")
    assert len(t) == 18 and (t.r3_posicao <= 20).sum() == 13 and (r.loc[t.cod_ibge].posicao_com_condicoes <= 20).sum() == 2
    larg = 100 * ((q.r1_pos_sup - q.r1_pos_inf) / q.r1_escore.notna().sum()).median(); assert abs(larg - 27) < 1, larg
    k = q.set_index("cod_ibge"); assert [k.municipio[c] for c in D.QUATRO] == ["Curitiba", "Presidente Lucena", "Alto Alegre", "Porto Alegre"]
    assert round(100 * (q.r4_faixa_posicao == "sem posição definida").sum() / q.r4_escore.notna().sum()) == 96


def test_fase6_versao_2():
    e = n.ef.loc["fiscal"].efeito_10pct; assert (round(100 * e.l_rec, 1), round(100 * e.l_desp, 1), round(100 * e.l_admleg, 1)) == (2.9, 2.1, 2.2)      # contas de 2014 a 2022; a versão 1 dava 2,5 / 0,7 / -0,7
    c = md(6, "comparacao_periodos"); assert set(c.metodo) and n.ips.ic_inf < 0 < n.ips.ic_sup


def test_fusao():
    f = md(7, "fusao_resumo").set_index("cenario").loc[D.FUSAO]; assert round(f.fpm_antes_bi - f.fpm_depois_bi, 1) == 10.8 == round(f.fpm_perdido_bi, 1)
    a = md(7, "fusao_por_funcao"); a = a[a.cenario == D.FUSAO]; assert round(a.contabil_central.sum(), 1) == 17.8 and round(a.realizavel_ano10_central.sum(), 1) == 2.3


def test_texto():
    assert not re.search(r"\bnan\b|None|s/d|—|–", txt), "valor ausente ou travessão no texto"
    for f in re.findall(r"\((figuras/[^)]+)\)", txt): assert (T.DEST / f).exists(), f
    assert txt == (T.DEST / "relatorio_executivo.md").read_text(encoding="utf-8"), "o .md não é o texto atual"


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"): v(); print("ok", k)
