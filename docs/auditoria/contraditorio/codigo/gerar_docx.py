"""Converte o relatório, a matriz e os anexos em Word."""
import re, sys; from pathlib import Path; from docx import Document; from docx.shared import Pt, Cm, RGBColor; from docx.oxml.ns import qn; from docx.oxml import OxmlElement
B = Path(__file__).resolve().parents[1]; d = Document(); s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(2); st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5); st.paragraph_format.space_after = Pt(5)
for n in (1, 2, 3): d.styles[f"Heading {n}"].font.color.rgb = RGBColor(0x1f, 0x4e, 0x79); d.styles[f"Heading {n}"].font.name = "Calibri"
def rico(p, t, tam=None):
    for x in re.split(r"(\*\*.+?\*\*|`.+?`)", t):
        if not x: continue
        r = p.add_run(x.strip("*") if x.startswith("**") else x.strip("`") if x.startswith("`") else x); r.bold = x.startswith("**")
        if x.startswith("`"): r.font.name = "Consolas"; r.font.size = Pt((tam or 10.5)-1)
        elif tam: r.font.size = Pt(tam)
def tabela(L):
    R = [[c.strip() for c in l.strip().strip("|").split("|")] for l in L if not re.fullmatch(r"[|:\-\s]+", l.strip())]; n = len(R[0]); t = d.add_table(rows=0, cols=n); t.style = "Light Grid Accent 1"; mx = [min(max(len(r[j]) for r in R), 60)+4 for j in range(n)]; W = [17*m/sum(mx) for m in mx]; W = [max(w, 1.5) for w in W]; W = [17*w/sum(W) for w in W]; t.autofit = False
    for i, r in enumerate(R):
        c = t.add_row(); pr = c._tr.get_or_add_trPr(); e = OxmlElement("w:cantSplit"); pr.append(e)
        if i == 0: h = OxmlElement("w:tblHeader"); pr.append(h)
        for j, x in enumerate(r): c.cells[j].width = Cm(W[j]); p = c.cells[j].paragraphs[0]; p.paragraph_format.space_after = Pt(1); rico(p, x if i == 0 or j == 0 else x, 9); [setattr(q, "bold", (i == 0) or bool(q.bold) ) for q in p.runs]
    d.add_paragraph().paragraph_format.space_after = Pt(2)
def md(t, nivel=0):
    L = t.split("\n"); i = 0
    while i < len(L):
        l = L[i]
        if l.startswith("|"):
            j = i
            while j < len(L) and L[j].startswith("|"): j += 1
            tabela(L[i:j]); i = j; continue
        if m := re.match(r"(#+) (.*)", l): d.add_heading(m[2].replace("`", ""), min(len(m[1])-1+nivel, 3) if len(m[1])+nivel > 1 else 0)
        elif m := re.match(r"!\[(.*?)\]\((.*?)\)", l): d.add_picture(str(B/m[2]), width=Cm(16)); p = d.add_paragraph(); r = p.add_run(m[1]); r.italic = True; r.font.size = Pt(9)
        elif m := re.match(r"(\s*)- (.*)", l): rico(d.add_paragraph(style="List Bullet 2" if m[1] else "List Bullet"), m[2])
        elif re.match(r"\d+\. ", l): p = d.add_paragraph(); p.paragraph_format.left_indent = Cm(.8); p.paragraph_format.first_line_indent = Cm(-.6); rico(p, l)
        elif l.strip(): rico(d.add_paragraph(), l)
        i += 1
md((B/"relatorio_contraditorio.md").read_text())
for a in ("matriz_contraditorio", "novos_problemas", "plano_de_correcoes", "divergencias_nao_resolvidas"): d.add_page_break(); md((B/f"{a}.md").read_text().replace("# ", "# Anexo: ", 1), 1)
d.core_properties.author = ""; d.core_properties.title = "Projeto Federa: contraditório do parecer independente"; d.save(B/"relatorio_contraditorio.docx")
