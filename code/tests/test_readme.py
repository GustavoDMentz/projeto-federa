"""Testes do README: imagens, links, âncoras e números iguais aos das tabelas. Uso: python3 -I code/tests/test_readme.py"""
import re, sys, traceback, unicodedata, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from federa import config, fpm
from federa.executivo_dados import FAIXAS
from federa.fase2_figuras import br

T = (config.ROOT / "README.md").read_text(encoding="utf-8"); ler = lambda f, n: pd.read_parquet(config.PROCESSED / f"fase{f}" / f"{n}.parquet"); csv = lambda n: pd.read_csv(config.PROCESSED / n)


def tem(*t):
    for x in t: assert x in T, x


def test_imagens_tem_texto_alternativo_e_links_existem():
    im = re.findall(r'<source media="\(prefers-color-scheme: dark\)" srcset="([^"]+)">\s*<img src="([^"]+)" alt="([^"]+)">', T); assert len(im) == T.count("<picture>") == T.count("<img ") == 14 and all(len(a) > 60 for _, _, a in im) and T.index("r3_mapa") < T.index("## ") and "![" not in T
    for e, c, _ in im: assert (config.ROOT / e).exists() and (config.ROOT / c).exists() and Path(e).name == Path(c).name, c
    for x in re.findall(r"\]\(([^)]+)\)", T):
        if not x.startswith(("http", "#")): assert (config.ROOT / x.split("#")[0]).exists(), x
    anc = {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in re.findall(r"^#+ (.+)$", re.sub(r"```.*?```", "", T, flags=re.S), re.M)}
    for x in re.findall(r"\]\(#([^)]+)\)", T): assert x in anc, x
    assert T.count("<details>") == T.count("</details>") and T.count("```") % 2 == 0


def test_quem_recebe():
    b = ler(7, "base_fase7").assign(faixa=lambda d: d.faixa.astype(str)); g = b.groupby("faixa").agg(p=("pop2025", "sum"), v=("fpm_atual", "sum"), n=("v" if "v" in b else "uf", "size")).loc[FAIXAS]; s = 100 * g[["p", "v"]] / g[["p", "v"]].sum()
    tem(f"{br(s.p.iloc[0], 1)}% da população e {br(s.v.iloc[0], 1)}% do fundo", f"{br(g.n.iloc[0])} cidades de até 5 mil", f"R$ {br((g.v / g.p).iloc[0])} por morador", f"recebem R$ {br((g.v / g.p).iloc[-1])}", f"média do país é R$ {br(g.v.sum() / g.p.sum())}", f"{br(s.p.iloc[-1], 1)}% da população e {br(s.v.iloc[-1], 1)}% do FPM")


def test_regra_e_tempo():
    from federa import readme_figuras as G
    d = G.exemplos(); a, b, c, z = (d.iloc[i] for i in (0, 1, 2, 5)); assert (d.tcu_situacao == "igual à regra").all() and d.mi.iloc[:3].max() - d.mi.iloc[:3].min() < .01
    tem(f"{a.municipio}, com {br(a.pop2025)} moradores, {b.municipio}, com {br(b.pop2025)}, e {c.municipio}, com {br(c.pop2025)}, recebem R$ {br(a.mi)} milhões cada", f"R$ {br(a.pc)}, R$ {br(b.pc)} e R$ {br(c.pc)}", f"{z.municipio}, com {br(z.pop2025)}, recebe R$ {br(z.mi)} milhões, ou R$ {br(z.pc)} por morador", "86,4%", "3,6%")
    p = ler(7, "base_fase7"); p = p.assign(pc=p.fpm_atual / p.pop2025); m = p.loc[p.pc.idxmax()]; assert m.pop2025 == p.pop2025.min(); tem(f"R$ {br(m.pc)} em {m.municipio}", *(f"R$ {br(p[p.municipio == k].pc.iloc[0])} em {k}" for k in ("Guarulhos", "São Paulo"))); assert fpm.PARTES == {"capitais": .10, "interior": .864, "reserva": .036}
    t = ler(7, "fpm_crescimento_real"); tem(*(f"{br(a)} em {int(b)}" for a, b in zip(t.fpm_real_bi, t.ano)))


def test_efeitos_e_simulacoes():
    f = ler(6, "despesa_familia"); e = lambda n, v: "+" + br(float(f[(f.especificacao == n) & (f.variavel == v)].efeito_10pct.iloc[0]), 1) + "%"; V, P = "Versão auditada: 2014 a 2022", "Efeito fixo por cidade e período (só dentro dos períodos)"
    tem(f"{e(V, 'l_rec')} para 10% a mais", f"{e(V, 'l_desp')} juntando 2014 a 2022, {e(P, 'l_desp')} dentro de cada período", "não cite um valor único"); i = csv("novos_dados/ideb_fpm.csv"); i = i[i.papel == "principal"].set_index("etapa").efeito_10pct; tem(f"mais {br(i['iniciais'], 3)} nos anos iniciais e mais {br(i['finais'], 3)} nos finais")
    s = csv("novos_dados/rais_salarios.csv").custo_mi / 1e3; m = ler(7, "fusao_metricas").set_index("medida").central; d = csv("novos_dados/deslocamento_resumo.csv").set_index("medida").valor
    tem(f"R$ {br(s.min(), 1)} a {br(s.max(), 1)} bilhões por ano", f"R$ {br(m['Economia contábil teórica'], 1)} bilhões por ano", f"R$ {br(m['Economia condicionada à receita'], 1)} a {br(m['Realizável no 10º ano, serviços fixos'], 1)} bilhões por ano", f"{br(d.minutos_mediana)} minutos na cidade mediana", f"R$ {br(m['FPM que vai para outras cidades'], 1)} bilhões por ano")


def test_dependencia_e_situacao_das_correcoes():
    d = ler(2, "p4_dependencia_faixa").transferencias_sobre_receita * 100; h = ler(4, "sih_faixas").assign(f=lambda x: x.faixa.astype(str)).set_index("f").pct_fora; tem(f"Repasses são {br(d.iloc[0])}% da receita nas cidades de até 5 mil habitantes e {br(d.iloc[8])}%", f"são {br(h['até 5 mil'])}% nas de até 5 mil e {br(h['mais de 500 mil'])}%")
    m = (config.ROOT / "docs/auditoria/matriz_de_resolucao.md").read_text(encoding="utf-8"); s = re.findall(r"^\| C\d\d \|(?:[^|]*\|){3} ([^|]+) \|", m, re.M); tem(f"{s.count('Implementada e validada')} validadas, {s.count('Implementada parcialmente')} parcial e {s.count('Encerrada por limitação metodológica')} encerrada")


if __name__ == "__main__":
    e = 0; so = sys.argv[1:]
    for n, t in list(globals().items()):
        if n.startswith("test_") and (not so or n in so):
            try: t(); print("ok", n, flush=True)
            except Exception: e += 1; print("FALHOU", n, flush=True); traceback.print_exc()
    sys.exit(e > 0)
