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
    im = re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", T); assert len(im) >= 11 and all(len(a) > 60 for a, _ in im)
    for x in re.findall(r"\]\(([^)]+)\)", T):
        if not x.startswith(("http", "#")): assert (config.ROOT / x.split("#")[0]).exists(), x
    anc = {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in re.findall(r"^#+ (.+)$", re.sub(r"```.*?```", "", T, flags=re.S), re.M)}
    for x in re.findall(r"\]\(#([^)]+)\)", T): assert x in anc, x
    assert T.count("<details>") == T.count("</details>") and T.count("```") % 2 == 0


def test_quem_recebe():
    b = ler(7, "base_fase7").assign(faixa=lambda d: d.faixa.astype(str)); g = b.groupby("faixa").agg(p=("pop2025", "sum"), v=("fpm_atual", "sum"), n=("v" if "v" in b else "uf", "size")).loc[FAIXAS]; s = 100 * g[["p", "v"]] / g[["p", "v"]].sum()
    tem(f"{br(s.p.iloc[0], 1)}% da população e {br(s.v.iloc[0], 1)}% do fundo", f"{br(g.n.iloc[0])} cidades de até 5 mil", f"R$ {br((g.v / g.p).iloc[0])} por morador", f"recebem R$ {br((g.v / g.p).iloc[-1])}", f"média do país é R$ {br(g.v.sum() / g.p.sum())}", f"{br(s.p.iloc[-1], 1)}% da população e {br(s.v.iloc[-1], 1)}% do FPM")


def test_regra_e_tempo():
    q = ler(7, "base_fase7").tcu_cota_unitaria_uf.median(); v = lambda x: float(fpm.coeficiente([x])[0]) * q; assert v(1000) == v(10180); tem(f"R$ {br(v(1000) / 1000)} com mil habitantes", f"R$ {br(v(10180) / 10180)} com 10,2 mil", "86,4%", "3,6%"); assert fpm.PARTES == {"capitais": .10, "interior": .864, "reserva": .036}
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
