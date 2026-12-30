"""Testes do painel: compara os arquivos publicados com as tabelas das fases (lidas em CSV, não pelo código que gera o painel) e com os relatórios.
Uso: python3 -I code/tests/test_painel.py"""
import json, math, re, sys
from pathlib import Path
import pandas as pd

R = Path(__file__).resolve().parents[2]; P = R / "relatorios" / "painel"; csv = lambda f, n: pd.read_csv(R / f"processed/fase{f}/{n}.csv").set_index("cod_ibge")
L = json.loads((P / "publicacao/municipios.json").read_text()); d = pd.DataFrame(L[1:], columns=L[0]).set_index("cod_ibge")
T = json.loads((P / "publicacao/textos.json").read_text())[0]; M = json.loads((P / "publicacao/mapa.json").read_text())[0]
QUATRO = {4106902: ("Curitiba", "PR"), 4315149: ("Presidente Lucena", "RS"), 4300554: ("Alto Alegre", "RS"), 4314902: ("Porto Alegre", "RS")}


def igual(a, b, tol, nome):
    """Mesmos valores e os mesmos ausentes, em todas as cidades."""
    b = b.reindex(a.index); a, b = a.astype(float), b.astype(float); assert (a.isna() == b.isna()).all(), (nome, "ausentes", (a.isna() != b.isna()).sum()); m = (a - b).abs().max(); assert m <= tol, (nome, m)


def test_cidades():
    assert len(d) == 5571 and d.index.is_unique and [(d.nome[c], d.uf[c]) for c in QUATRO] == list(QUATRO.values())
    assert sorted(d.uf[d.nome == "Alto Alegre"]) == ["RR", "RS", "SP"]


def test_rankings():
    for i in range(1, 6):
        x, e = csv(5, f"ranking_{i}_nacional"), csv(5, f"ranking_{i}_estadual")
        for a, b in (("", "posicao"), ("i", "pos_inf"), ("s", "pos_sup")): igual(d[f"r{i}{a}"], x[b], 0, f"r{i}{a}")
        for a, b in (("u", "pos_uf"), ("ui", "pos_uf_inf"), ("us", "pos_uf_sup")): igual(d[f"r{i}{a}"], e[b], 0, f"r{i}{a}")
        assert (d[f"r{i}f"].dropna().map(lambda k: T["faixas"][int(k)]) == x.faixa_posicao.reindex(d.index).dropna()).all()
    x = csv(5, "ranking_3_nacional"); igual(d.r6, x.posicao_com_condicoes, 0, "r6"); igual(d.r6s, x.pos_sup_com_condicoes, 0, "r6s")
    c = pd.read_csv(R / "processed/fase5/resumo_confianca.csv").set_index("ranking").loc["r3_condicoes"]      # faixa da 3b refeita com o intervalo arredondado: uma cidade no limite pode mudar
    assert all(abs((d.r6f == k).sum() - c[f]) <= 1 for k, f in enumerate(T["faixas"]))


def test_dinheiro_e_condicoes():
    a, s, f, q = csv(3, "base_analise_fase3"), csv(4, "sih_municipios"), csv(7, "fpm_municipios"), csv(5, "quadro_municipios")
    for k, b, t in (("ips", q.ips, .006), ("capac", q.capacidade, .51), ("trib", q.tributos, .51), ("rec", a.rec_corrente_bruta_pc_m, .51), ("gasto", a.desp_total_exceto_intra_liq_pc_m, .51), ("admleg", a.admleg_pc_m, .51), ("saude", a.desp_f10_saude_liq_pc_m, .51),
                    ("educ", a.desp_f12_educacao_liq_pc_m, .51), ("invest", a.desp_investimentos_liq_pc_m, .51), ("dep_transf", 100 * a.dep_transf, .051), ("dep_fpm", 100 * a.dep_fpm, .051), ("pobreza", 100 * a.pobreza22, .051), ("renda", a.renda_dom_pc_media_2022, .51), ("pib", a.pib_pc_m, .51),
                    ("nhb", a.dim_necessidades, .006), ("fbe", a.dim_fundamentos, .006), ("opo", a.dim_oportunidades, .006), ("int_fora", s.pct_fora, .051), ("int_de_fora", s.pct_de_fora, .051), ("fpm", f.fpm_A_atual, .51), ("fpm_hab", f.fpm_A_atual / f.pop2025, .51), ("sorteios", f.ganha_pct_sorteios_com_escala, .051)): igual(d[k], b, t, k)


def test_cenarios():
    f, c = csv(7, "fpm_municipios"), csv(2, "cenarios_municipios"); r = pd.read_csv(R / "processed/fase7/fpm_resumo.csv").iloc[1:]; r2 = pd.read_csv(R / "processed/fase2/cenarios_resumo.csv").iloc[1:4]
    nomes = [x for x in f.columns if x.startswith("fpm_P")]; ks = [k for k in T["cenarios"] if k[0] == "P"]; assert len(nomes) == len(ks) == 11
    for k, n in zip(ks, nomes): igual(d[k], f[n], .51, k)
    for k, n in (("S1", "S1_regra_sem_protecao"), ("S2", "S2_sem_degraus"), ("S3", "S3_cota_nacional")): igual(d[k], c[n], .51, k)
    for k, x in list(zip(ks, r.itertuples())) + list(zip(("S1", "S2", "S3"), r2.itertuples())):
        dif = d[k] - d.fpm; t = T["cenarios"][k]; assert ((dif > 1).sum(), (dif < -1).sum()) == (x.ganham, x.perdem) == (t["ganham"], t["perdem"]), k
        assert (dif / d.rec25 < -.2).sum() == x.perdem_mais_20pct_receita == t["perdem20"] and abs(d[k].sum() - d.fpm.sum()) < 5e3, k
    g = pd.read_csv(R / "processed/fase7/fpm_por_faixa.csv")
    for k, n in zip(ks, r.cenario):
        for x in g[g.cenario == n].itertuples(): m = d[d.faixa_fpm == T["faixas_fpm"].index(x.faixa)]; assert abs(100 * (m[k].sum() / m.fpm.sum() - 1) - x.variacao_pct) < .01


def test_relatorios():
    """Números impressos nos relatórios das Fases V e VII e no executivo."""
    assert [int(d.r1[c]) for c in QUATRO] == [6, 13, 16, 352] and [(int(d.r1i[c]), int(d.r1s[c])) for c in QUATRO] == [(2, 108), (3, 219), (7, 765), (66, 1328)]
    assert [int(d.r3[c]) for c in QUATRO] == [3, 50, 91, 301] and [int(d.r6[c]) for c in QUATRO] == [860, 325, 32, 3510] and [int(d.r5[c]) for c in QUATRO] == [2, 46, 95, 232]      # eram 47 e 233: a matriz de internações entre Estados foi corrigida (C06)
    assert [int(d.r2[c]) for c in QUATRO] == [2656, 558, 154, 2592]
    m = d[d.faixa_fpm == 0]; assert round(m.fpm.sum() / m.pop25.sum()) == 4636 and round(100 * (m.P2.sum() / m.fpm.sum() - 1)) == -77 and round(d.dep_transf.median()) == 88
    assert T["confianca"]["4"]["sem_posicao"] == 96 and T["economia"]["fundir"] == dict(papel=17.8, real=2.3, real_i=1.9, real_s=2.8, fpm=10.8)
    assert T["efeito"]["valor"] == [2.9, 2.3, 2.1, 1.4, 1.3, 0.8] and len(T["efeito"]["rotulos"]) == 6 and [x["valor"] for x in T["economia"]["fusao"]] == [17.8, 1.4, 2.3, 1.5, 10.8]      # C04 e C11: família de modelos e cenários, não um valor só


def test_limites():
    """População contra os limites do FPM: refeito aqui a partir do CSV, sem usar o código do painel."""
    q = pd.read_csv(R / "processed/fase6/populacoes_referencia.csv"); X = {str(a).replace(".0", ""): g["pop"] for a, g in q.groupby("ano_pop")}; Q = T["populacao"]; A = {a["id"]: a for a in Q["anos"]}; assert set(X) == set(A) and len(A) == 20
    assert Q["limites"][:6] == [10188, 13584, 16980, 23772, 30564, 37356] and Q["coef"][:3] == [.6, .8, 1.0] and all((l - Q["inicio"]) % Q["largura"] == 0 for l in Q["limites"][:6])
    for k, x in X.items():
        assert A[k]["n"] == len(x) and sum(A[k]["barras"]) == ((x > 6792) & (x <= 33960)).sum() and A[k]["barras"][12] == x.between(10189, 10471).sum() and A[k]["barras"][11] == x.between(9906, 10188).sum(), k
        for l, (u, v) in zip(Q["limites"], A[k]["lim"]): assert u == ((x <= l) & (x > .98 * l)).sum() and v == ((x > l) & (x <= 1.02 * l)).sum(), (k, l)
        assert A[k]["dist"][6] + A[k]["dist"][7] == sum(((x > 1.02 * l) & (x <= 1.06 * l)).sum() for l in Q["limites"][:6]) and [A[k]["dist"][4], A[k]["dist"][5]] == [sum(z) for z in zip(*A[k]["lim"][:6])], k
    assert A["2022.5"]["lim"][:5] == [[20, 104], [21, 91], [24, 73], [26, 67], [17, 40]] and A["2021"]["lim"][0] == [30, 39]                       # números de referência, calculados à parte
    f = pd.read_csv(R / "processed/fase6/densidade_por_ano.csv").set_index("ano_pop")                                                          # Fase VI: mede a partir de meio habitante além do limite
    for k in A: assert abs(sum(l[0] for l in A[k]["lim"]) - f.abaixo_2pct[float(k)]) <= 3 and abs(sum(l[1] for l in A[k]["lim"]) - f.acima_2pct[float(k)]) <= 3, k
    w = q.pivot(index="cod_ibge", columns="ano_pop", values="pop"); dentro = lambda x, a, b: pd.concat([(x > (1 + a / 100) * l) & (x <= (1 + b / 100) * l) for l in Q["limites"][:6]], axis=1).any(axis=1)
    m = dentro(w[2024.], 2, 6); assert Q["origem2024"] == dict(total=int(m.sum()), de_0_a_2=int((m & dentro(w[2022.5], 0, 2)).sum()), de_0_a_4=int((m & dentro(w[2022.5], 0, 4)).sum()))
    s26 = {k: a["dist"][6] + a["dist"][7] for k, a in A.items()}; assert min(s26["2024"], s26["2025"]) > 1.25 * max(s26[str(y)] for y in range(2014, 2022))           # o deslocamento que a página afirma


def test_mapa():
    """O contorno remontado dos arcos tem a mesma área do arquivo do IBGE, cidade a cidade."""
    area = lambda p: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2; A = []
    for a in M["arcos"]:
        p = [(a[1], a[2])]
        for i in range(3, len(a), 2): p.append((p[-1][0] + a[i], p[-1][1] + a[i + 1]))
        A.append(p)
    orig = {}
    for g in json.loads((R / "raw/ibge/malha/municipios_qualidade_minima.geojson").read_text())["features"]:
        G = g["geometry"]; orig[g["properties"]["codarea"]] = sum(area([(round(x * 1000), round(y * 1000)) for x, y, *_ in an]) for pol in ([G["coordinates"]] if G["type"] == "Polygon" else G["coordinates"]) for an in pol)
    assert set(orig) == set(M["formas"]) and set(map(str, d.index)) - set(orig) == {"5101837"}
    for c, f in M["formas"].items():
        s = 0
        for refs in f:
            p = []
            for r in refs: q = A[r >> 1][::-1] if r & 1 else A[r >> 1]; assert not p or p[-1] == q[0], c; p += q[1:] if p else q
            assert p[0] == p[-1], c; s += area(p[:-1])
        assert abs(s - orig[c]) < 1e-6 * max(1, orig[c]), (c, s, orig[c])


def test_arquivo_unico():
    h = (P / "painel_federa.html").read_text(encoding="utf-8"); assert not re.search(r"(?:src|href)=[\"']https?://", h) and "fetch(" in h
    for k in ("municipios", "mapa", "textos"): assert re.search(f'<script type="application/json" id="d-{k}">(.*?)</script>', h, re.S).group(1) == (P / f"publicacao/{k}.json").read_text(encoding="utf-8")
    for x in (json.dumps(T, ensure_ascii=False), re.sub(r"base64,[^)]*", "", (P / "publicacao/index.html").read_text(encoding="utf-8"))): assert not re.search(r"\bnan\b|—|–", x)


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"): v(); print("ok", k)
