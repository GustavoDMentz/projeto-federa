"""Totais nacionais por ano de nascidos vivos, pré-natal e óbitos infantis, pedidos ao TabNet por Unidade da Federação e somados, contra a soma municipal do projeto.
Consulta própria, sem code/federa. Uso: python3 -I code/validacao/indicadores_sociais.py"""
import re, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd

R = Path(__file__).resolve().parents[2]; S = R / "docs/auditoria/evidencias"; B = "http://tabnet.datasus.gov.br/cgi/"
def abre(u, d=None): return urllib.request.urlopen(urllib.request.Request(u, d, {"User-Agent": "Mozilla/5.0"}), timeout=90).read().decode("latin1")
def pede(d, linha, inc, extra=()):
    h = abre(B + "deftohtm.exe?" + d); sel = {m[1]: re.findall(r'<option value="([^"]*)"[^>]*>([^<\r\n]*)', m[2], re.I) for m in re.finditer(r'<select[^>]*name="([^"]+)"[^>]*>(.*?)</select>', h, re.I | re.S)}
    arq = [v for v, t in sel["Arquivos"] if re.search(r"(09|1\d|2[0-4])\.dbf$", v)]; i = next(v for v, t in sel["Incremento"] if re.search(inc, t)); p = [("Linha", next(v for v, t in sel["Linha"] if re.search(linha, t))), ("Coluna", "--Não-Ativa--"), ("Incremento", i)] + [("Arquivos", a) for a in arq]
    for n in sel:
        if n not in ("Linha", "Coluna", "Incremento", "Arquivos"): v = [x for x, t in sel[n] for e, r in extra if e in n and re.search(r, t)]; p += [(n, x) for x in (v or ["TODAS_AS_CATEGORIAS__"])]
    t = abre(B + "tabcgi.exe?" + d, urllib.parse.urlencode(p + [("formato", "prn"), ("mostre", "Mostra")], encoding="latin1").encode()); pre = re.search(r"<PRE>(.*?)</PRE>", t, re.S | re.I)[1]
    return {int(m[1]): int(m[2]) for m in re.finditer(r'"(\d{4})";(\d+)', pre)}
s = pd.read_parquet(R / "raw/datasus/sim_sinasc_2009_2024.parquet").groupby("ano")[["nascidos", "obitos_inf", "prenatal7"]].sum(); T = {"nascidos": pede("sinasc/cnv/nvbr.def", r"^Ano", r"Nascim"), "prenatal7": pede("sinasc/cnv/nvbr.def", r"^Ano", r"Nascim", [("pr", r"^\s*7 ou mais")]), "obitos_inf": pede("sim/cnv/inf10br.def", r"^Ano", r"bitos")}
L = pd.concat([pd.DataFrame(dict(indicador=k, ano=list(v), tabnet=list(v.values()))) for k, v in T.items()]); L["projeto"] = [s[k].get(a) for k, a in zip(L.indicador, L.ano)]; L["diferenca"] = L.projeto - L.tabnet; L["diferenca_pct"] = 100 * L.diferenca / L.tabnet; L.to_csv(S / "fonte_indicadores_sociais.csv", index=False); print(L.to_string())
