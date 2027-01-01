"""Relatório técnico único do Projeto Federa: junta as Fases I a VII.

Uso:  python3 -I relatorio_unico.py --raiz PASTA_DO_REPOSITORIO --destino PASTA_DE_SAIDA

Só lê tabelas prontas de processed/. Não refaz nenhuma análise. Os números do texto entram pelas expressões
entre chaves duplas de relatorio_unico_texto.md; uma linha que não exista na tabela interrompe o programa.
Saídas: relatorio_tecnico_federa.md, .docx e .pdf, figuras/, analise_de_sensibilidade.csv, registro_de_hipoteses.csv.
Precisa de pandas; para o Word, pandoc e python-docx; para o PDF, LibreOffice."""
from __future__ import annotations
import argparse, math, re, shutil, subprocess, sys
from pathlib import Path
import pandas as pd

AQUI = Path(__file__).resolve().parent
P = argparse.ArgumentParser(); P.add_argument("--raiz", type=Path, required=True); P.add_argument("--destino", type=Path, required=True)
A = P.parse_args(); PROC = A.raiz / "processed"; DEST = A.destino; NOME = "relatorio_tecnico_federa"
CACHE: dict[str, pd.DataFrame] = {}; USOS: list[tuple] = []; LARG: list[list[float]] = []


def ler(t):
    if t not in CACHE:
        p = PROC / f"{t}.csv"
        if t.startswith("infraestrutura/") and not p.exists(): p = AQUI.parent / "infraestrutura" / "processed" / f"{t}.csv"      # antes de entrar no repositório
        CACHE[t] = pd.read_csv(p if p.exists() else str(p) + ".gz", low_memory=False)
    return CACHE[t]


def num(v, d=0, sinal=False):
    """Número no formato brasileiro, com sinal de menos tipográfico."""
    v = float(v)
    if math.isnan(v): return "s/d"
    v = round(v, d); v = 0.0 if v == 0 else v
    s = f"{abs(v):,.{d}f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return ("−" if v < 0 else "+" if sinal and v > 0 else "") + s


def linha(t, **f):
    d = ler(t)
    for c, x in f.items():
        d = d[d[c].astype(str).str.startswith(x[:-1])] if isinstance(x, str) and x.endswith("*") else d[d[c] == x]
    if len(d) != 1: raise SystemExit(f"{t}: {len(d)} linhas para {f}")
    return d.iloc[0]


def X(t, c, **f):
    v = linha(t, **f)[c]; USOS.append((t, c, str(f), v)); return float(v)


def V(t, c, d=0, k=1, **f): return num(X(t, c, **f) * k, d)
def S(t, c, d=0, k=1, **f): return num(X(t, c, **f) * k, d, True)


def I(t, c, a="ic_inf", b="ic_sup", d=1, k=1, sinal=True, pc="", **f):
    x, y, z = (num(X(t, q, **f) * k, d, sinal) for q in (c, a, b)); return f"{x}{pc} ({y} a {z})"


def p(t, c, **f):
    v = X(t, c, **f); return "menos de 0,001" if v < .001 else num(v, 3 if v < .05 else 2)


def tab(cab, linhas, larg, alin=None):
    """Tabela em Markdown; larg são as larguras em cm no Word (soma de até 17)."""
    LARG.append(larg); alin = alin or ["e"] + ["d"] * (len(cab) - 1); tr = lambda s: str(s).replace("|", "/").replace("\n", " ").replace("R$)", "R\\$)")
    w = [max(3, round(x * 6)) for x in larg]
    r = ["| " + " | ".join(map(tr, cab)) + " |", "|" + "|".join((":" + "-" * n) if a == "e" else ("-" * n + ":") for n, a in zip(w, alin)) + "|"]
    return "\n".join(r + ["| " + " | ".join(map(tr, l)) + " |" for l in linhas])


F = ["até 5 mil", "5 a 10,2 mil", "10,2 a 17 mil", "17 a 30,6 mil", "30,6 a 50,9 mil", "50,9 a 101,9 mil", "101,9 a 156,2 mil", "156,2 a 500 mil", "mais de 500 mil"]
F3 = ["até 5 mil", "5 a 10,2 mil", "10,2 a 20 mil", "20 a 50 mil", "50 a 100 mil", "100 a 500 mil", "mais de 500 mil"]


def fora(nivel, faixa=None):
    """Parcela dos estudantes que estuda em outra cidade, pelo Censo 2022, contada em pessoas."""
    d = ler("fase4/base_regional"); d = d if faixa is None else d[d.pop_censo2022 <= 5000]
    return num(100 * d[f"est_{nivel}_fora_2022"].sum() / d[f"est_{nivel}_2022"].sum())


sys.path.insert(0, str(AQUI))
import relatorio_unico_tabelas as T      # tabelas, hipóteses, sensibilidade e referências


def preencher(txt, amb):
    def sub(m):
        try: return str(eval(m.group(1), amb))
        except SystemExit as e: raise SystemExit(f"{e}\n  em {m.group(0)}")
        except Exception as e: raise SystemExit(f"{type(e).__name__}: {e}\n  em {m.group(0)}")
    return re.sub(r"\{\{(.+?)\}\}", sub, txt, flags=re.S)


def word(md, docx_):
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
    subprocess.run(["pandoc", "-f", "markdown-tex_math_dollars", str(md), "-o", str(docx_), "--resource-path", str(DEST)], check=True)
    d = docx.Document(str(docx_)); AZUL, TINTA, CINZA = RGBColor(0x1B, 0x5E, 0xA8), RGBColor(0x19, 0x19, 0x19), RGBColor(0x59, 0x59, 0x59)

    def el(nome, **k):
        o = OxmlElement(nome)
        for a, v in k.items(): o.set(qn("w:" + a), str(v))
        return o

    for s in d.sections:
        s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2); s.top_margin, s.bottom_margin = Cm(1.9), Cm(1.8); s.footer_distance = Cm(.9); s.gutter = 0
        q = s.footer.paragraphs[0]; q.alignment = AL.RIGHT; r = q.add_run("Projeto Federa, relatório técnico   |   "); r.font.size = Pt(8.5); r.font.color.rgb = CINZA
        r = q.add_run(); r.font.size = Pt(8.5); r.font.color.rgb = CINZA
        for x in (el("w:fldChar", fldCharType="begin"), None, el("w:fldChar", fldCharType="end")):
            if x is None: x = OxmlElement("w:instrText"); x.text = "PAGE"
            r._r.append(x)
    est = {s.name: s for s in d.styles}
    for nome, tam, cor, neg, antes, depois in (("Normal", 10.5, None, None, 0, 6), ("Body Text", 10.5, None, None, 0, 6), ("First Paragraph", 10.5, None, None, 0, 6), ("Compact", 10.5, None, None, 0, 3.5), ("Title", 22, TINTA, True, 0, 2),
                                               ("Subtitle", 13, CINZA, False, 0, 2), ("Date", 10, CINZA, False, 0, 8), ("TOC Heading", 14, AZUL, True, 10, 4), ("Heading 1", 16, AZUL, True, 18, 5), ("Heading 2", 12.5, TINTA, True, 12, 4), ("Heading 3", 11, TINTA, True, 9, 3), ("Verbatim Char", 9.5, None, None, None, None)):
        if nome not in est: continue
        s = est[nome]; s.font.name = "Calibri"; s.font.size = Pt(tam); f = s.element.get_or_add_rPr().get_or_add_rFonts()
        for a in list(f.attrib):
            if "heme" in a: del f.attrib[a]
        for a in ("ascii", "hAnsi", "cs", "eastAsia"): f.set(qn("w:" + a), "Calibri")
        if cor is not None: s.font.color.rgb = cor
        if neg is not None: s.font.bold = neg
        if antes is None: continue
        s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(antes), Pt(depois)
        if nome in ("Title", "Subtitle", "Date"): s.paragraph_format.alignment = AL.LEFT
        if nome.startswith("Heading"): s.paragraph_format.keep_with_next = True
    for q in list(d.paragraphs):
        if q.style.name == "Image Caption": q._p.getparent().remove(q._p)          # o título já está no gráfico; o texto alternativo fica
        elif q._p.findall(".//" + qn("wp:inline")): q.alignment = AL.CENTER; q.paragraph_format.keep_with_next = False
    for i in d.inline_shapes:
        k = min(Cm(16.6) / i.width, Cm(11.5) / i.height); i.width, i.height = int(i.width * k), int(i.height * k)
    if len(d.tables) != len(LARG): raise SystemExit(f"{len(d.tables)} tabelas no Word e {len(LARG)} no texto")
    ORD = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"]
    for t, L in zip(d.tables, LARG):
        assert len(t.columns) == len(L); k = 17 / sum(L); L = [x * k for x in L]; t.autofit = False; pr = t._tbl.tblPr; tam = 8 if len(L) >= 8 else 8.5 if len(L) >= 6 else 9
        for tag in ("w:tblW", "w:tblBorders", "w:tblLayout", "w:tblCellMar"):
            for x in pr.findall(qn(tag)): pr.remove(x)
        W = [round(c * 567) for c in L]; pr.append(el("w:tblW", w=sum(W), type="dxa"))
        b = OxmlElement("w:tblBorders"); [b.append(el("w:" + z, val="single", sz=4, space=0, color="D0D0D0")) for z in ("top", "bottom", "insideH")]; pr.append(b); pr.append(el("w:tblLayout", type="fixed"))
        m = OxmlElement("w:tblCellMar"); [m.append(el("w:" + z, w=w, type="dxa")) for z, w in (("top", 35), ("left", 60), ("bottom", 35), ("right", 60))]; pr.append(m)
        for g, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), W): g.set(qn("w:w"), str(w))
        for i, lin in enumerate(t.rows):
            tp = lin._tr.get_or_add_trPr(); tp.append(el("w:cantSplit"))
            if i == 0 and tp.find(qn("w:tblHeader")) is None: tp.append(el("w:tblHeader"))
            for c, w in zip(lin.cells, L):
                c.width = Cm(w)
                if i == 0: c._tc.get_or_add_tcPr().append(el("w:shd", val="clear", color="auto", fill="E8F1FB"))
                for q in c.paragraphs:
                    q.paragraph_format.space_before = q.paragraph_format.space_after = Pt(0)
                    if i == 0: q.paragraph_format.keep_with_next = True
                    for r in q.runs:
                        r.font.size = Pt(tam)
                        if i == 0: r.font.bold = True
        prox = t._tbl.getnext()
        if prox is not None and prox.tag == qn("w:p"): docx.text.paragraph.Paragraph(prox, d).paragraph_format.space_before = Pt(8)
        f = sorted(pr, key=lambda x: ORD.index(x.tag.split("}")[1]) if x.tag.split("}")[1] in ORD else 99)
        for x in f: pr.remove(x); pr.append(x)
    d.core_properties.title, d.core_properties.author = "Projeto Federa: relatório técnico", "Projeto Federa"
    d.save(str(docx_))


if __name__ == "__main__":
    (DEST / "figuras").mkdir(parents=True, exist_ok=True); amb = {**globals()}; T.ligar(amb)
    amb["T"] = T; amb["GI"] = T.GI; txt = preencher((AQUI / "relatorio_unico_texto.md").read_text(encoding="utf-8"), amb)
    for fase, arq in sorted(set(re.findall(r"\(figuras/(fase\d)_([^)]+)\)", txt))):
        orig = A.raiz / "relatorios" / fase / "figuras" / arq
        shutil.copyfile(orig, DEST / "figuras" / f"{fase}_{arq}")
    md = DEST / f"{NOME}.md"; md.write_text(txt, encoding="utf-8"); T.gravar_csv(DEST, preencher, amb)
    print(len(txt.split()), "palavras;", len(LARG), "tabelas;", len(USOS), "valores lidos de", len(CACHE), "tabelas do projeto")
    if shutil.which("pandoc"):
        word(md, DEST / f"{NOME}.docx")
        if shutil.which("soffice"): subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(DEST), str(DEST / f"{NOME}.docx")], check=True, capture_output=True)
