"""Fichas municipais do Projeto Federa: um PDF de duas páginas por município, um caderno por Estado e um índice.

Uso:  python3 -m pip install pandas pyarrow reportlab
      python3 -I code/run_fichas.py                       (cerca de um minuto)
      python3 -I code/run_fichas.py --destino /outra/pasta --cidades 4314902,4106902

Só lê as tabelas das Fases I a VII. Saídas em relatorios/fichas/ (ou --destino): fichas/<UF>/<cidade>-<uf>.pdf,
README.md e estados/<UF>.md (listas com links, para ler no GitHub), indice.html (busca no computador) e
cadernos/caderno-<uf>.pdf, que repete as fichas de cada Estado e por isso fica fora do repositório."""
from __future__ import annotations
import argparse, json, subprocess, sys, warnings
from concurrent.futures import ProcessPoolExecutor
from itertools import groupby
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import pandas as pd
from federa import config, fichas_dados as D, fichas_pdf as G


def estado(uf, t, an, ideb, med, mot, exc, versao, dest, caderno):
    """Gera as fichas e o caderno de um Estado; devolve (nome, uf, arquivo) e a menor folga no fim das páginas."""
    G.VERSAO = versao; pasta = dest / "fichas" / uf; pasta.mkdir(parents=True, exist_ok=True); L, folga = [], 999.; L1 = list(t.itertuples())
    arg = lambda x: (x, an.loc[x.Index], ideb.loc[x.Index] if x.Index in ideb.index else None, med, D.faltas(x, an.loc[x.Index], mot, exc))
    for x in L1:
        a = G.slug(x.nome, x.uf); c = G.novo(pasta / f"{a}.pdf", f"{x.nome}/{x.uf}: ficha municipal do Projeto Federa"); folga = min(folga, G.ficha(c, *arg(x))); c.save(); L.append((x.nome, x.uf, a))
    if caderno:
        (dest / "cadernos").mkdir(exist_ok=True); c = G.novo(dest / "cadernos" / f"caderno-{uf.lower()}.pdf", f"{D.ESTADOS[uf]}: fichas municipais do Projeto Federa"); G.indice(c, uf, [(x.nome, G.slug(x.nome, x.uf)) for x in L1])
        for x in L1: G.ficha(c, *arg(x), marcador=G.slug(x.nome, x.uf))
        c.save()
    return L, folga


def listas(dest, L, versao):
    """Páginas em Markdown: a de entrada, com os Estados, e uma por Estado, com um link para cada ficha."""
    (dest / "estados").mkdir(exist_ok=True); ufs = sorted(D.ESTADOS, key=lambda u: G.slug(D.ESTADOS[u], "")); n = {u: sum(x[1] == u for x in L) for u in ufs}
    for u in ufs:
        itens = []
        for letra, g in groupby((x for x in L if x[1] == u), key=lambda x: x[2][0].upper()): itens.append(f"**{letra}**  \n" + " · ".join(f"[{nome}](../fichas/{u}/{a}.pdf)" for nome, _, a in g))
        (dest / "estados" / f"{u}.md").write_text(f"# {D.ESTADOS[u]}: fichas de {n[u]} município{'s' if n[u] > 1 else ''}\n\n[Todos os Estados](../README.md)\n\n" + "\n\n".join(itens) + "\n", encoding="utf-8")
    linhas = "\n".join(f"| [{D.ESTADOS[u]}](estados/{u}.md) | {n[u]} |" for u in ufs)
    (dest / "README.md").write_text(f"""# Fichas dos municípios

Um PDF de duas páginas para cada um dos {G.num(len(L))} municípios: quem mora, dinheiro da prefeitura, progresso social, rankings com intervalo, serviços em outras cidades, Ideb e simulações do FPM. Veja um exemplo: [Porto Alegre](fichas/RS/porto-alegre-rs.pdf).

**Escolha o Estado** e depois a cidade:

| Estado | Fichas |
|:---|---:|
{linhas}

**No computador:** depois de baixar o repositório, abra `relatorios/fichas/indice.html` e digite o nome da cidade. Funciona sem internet.

> **Antes de citar.** Nada aqui mostra irregularidade de nenhum município nem mede a qualidade da gestão. Nos rankings, leia o intervalo, nunca a posição sozinha. As outras regras do FPM são simulações, não previsões nem propostas.

- **"Sem dado" e traço** são valores que a fonte não tem. A seção "O que falta nesta ficha" diz o motivo.
- **Ficam fora** os 57 indicadores do IPS, por direitos reservados, e a economia de fusões por cidade, que o estudo não consegue prever.
- **Refazer:** `python3 -I code/run_fichas.py`, que também monta um caderno em PDF por Estado, com índice clicável. Conferir com as tabelas: `python3 -I code/tests/test_fichas.py`.

Dados da versão {versao}. Textos em CC BY 4.0 e dados em ODbL 1.0: cite o Projeto Federa e a fonte original.
""", encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--destino", type=Path, default=config.ROOT / "relatorios" / "fichas"); p.add_argument("--cidades", help="códigos IBGE separados por vírgula; sem isso, gera todas"); p.add_argument("--versao", help="texto da versão dos dados no rodapé"); a = p.parse_args()
    versao = a.versao or "de " + subprocess.run(["git", "-C", str(config.ROOT), "log", "-1", "--format=%cd (%h)", "--date=format:%d/%m/%Y", "--", "processed", ":!processed/infraestrutura"], capture_output=True, text=True, check=True).stdout.strip()
    t = D.tabela(); an, med, ideb, mot = D.anual(), D.medianas(t), D.ideb(), D.motivos_ranking(); exc = pd.read_parquet(D.P / "fase5" / "anos_fiscais_excluidos.parquet").groupby("cod_ibge").ano.apply(list).to_dict()
    t = t.iloc[t.nome.map(lambda n: G.slug(n, "")).argsort(kind="stable")]                                    # ordem alfabética sem acentos; as medianas usam sempre todas as cidades
    if a.cidades: t = t.loc[[int(c) for c in a.cidades.split(",")]]
    a.destino.mkdir(parents=True, exist_ok=True); L, folga = [], 999.
    with ProcessPoolExecutor() as ex:
        for l, f in ex.map(estado, *zip(*[(uf, g, an[an.index.get_level_values(0).isin(g.index)], ideb, med, mot, exc, versao, a.destino, not a.cidades) for uf, g in t.groupby("uf")])): L += l; folga = min(folga, f)
    assert len({(u, x) for _, u, x in L}) == len(t), "nomes de arquivo repetidos"
    if not a.cidades:
        L.sort(key=lambda c: (c[2], c[1])); j = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
        h = (Path(G.__file__).parent / "fichas_indice.html").read_text(encoding="utf-8").replace("/*DADOS*/[]", j(L)).replace("/*ESTADOS*/{}", j(dict(sorted(D.ESTADOS.items(), key=lambda e: G.slug(e[1], "")))))
        (a.destino / "indice.html").write_text(h, encoding="utf-8")
        listas(a.destino, L, versao)
    print(f"ok: {len(t)} fichas em {a.destino}; menor folga no fim da página: {folga:.0f} pontos; versão {versao}")
