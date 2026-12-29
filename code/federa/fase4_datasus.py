"""SIH/SUS pelo TabNet oficial do DATASUS (tabelas agregadas; nenhum registro individual).

O TabNet não oferece a tabela "município de residência x município de internação". Ela é montada assim:
1. por Estado, tabela hospital x microrregião de internação;
2. grupos com no máximo um hospital por microrregião, tabela por município: cada linha revela a cidade de um hospital;
3. para cada cidade com hospital, tabela por município de residência, filtrada pelos hospitais dela.
Os pedidos são espaçados e as respostas ficam em cache, para não repetir consultas ao site."""
from __future__ import annotations
import hashlib, html, os, re, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
from . import config
from .fetch import _append, _now, MANIFEST_FILE

BASE = "https://tabnet.datasus.gov.br/cgi/"
CACHE = Path(os.environ.get("FEDERA_TABNET", "/tmp/federa_tabnet"))
RAWD = config.RAW / "datasus"
SIGLA = dict(zip("11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53".split(), "ro ac am rr pa ap to ma pi ce rn pb pe al se ba mg es rj sp pr sc rs ms mt go df".split()))
UFS = list(SIGLA.values()); ANO = 24; NA = "--Não-Ativa--"
_trava, _ult = threading.Lock(), [0.]; PAUSA = .35
_vagas = threading.Semaphore(6)                                              # no máximo 6 pedidos ao mesmo tempo
_forms = {}


def _abre(url, dados=None):
    for k in range(9):
        with _trava:
            e = _ult[0] + PAUSA - time.time()
            if e > 0: time.sleep(e)
            _ult[0] = time.time()
        try:
            with _vagas: return urllib.request.urlopen(urllib.request.Request(url, dados, {"User-Agent": config.USER_AGENT}), timeout=120).read().decode("latin1")
        except urllib.error.HTTPError as x:
            if x.code in (401, 403, 404, 407): raise
        except OSError: pass
        time.sleep(1 + 2 * k)
    raise RuntimeError(f"sem resposta: {url}")


def form(d):
    if d not in _forms:
        CACHE.mkdir(parents=True, exist_ok=True); f = CACHE / (d.replace("/", "_") + ".html")
        if not f.exists(): f.write_text(_abre(f"{BASE}deftohtm.exe?{d}"), encoding="latin1")
        s = f.read_text(encoding="latin1"); _forms[d] = {n: [(v, html.unescape(t).strip()) for v, t in re.findall(r'<option value="([^"]*)"[^>]*>([^<\n]*)', b, re.I)] for n, b in re.findall(r'<select[^>]*name="?([^" >]+)"?[^>]*>(.*?)</select>', s, re.S | re.I)}
    return _forms[d]


def ler_prn(r):
    m = re.search(r"<pre>(.*?)</pre>", r, re.S | re.I)
    if not m:
        if re.search(r"Nenhum registro", r, re.I): return pd.DataFrame()
        raise ValueError("resposta sem tabela: " + re.sub(r"<[^>]*>|\s+", " ", r)[:200])
    L = [x.strip() for x in html.unescape(m.group(1)).strip().split("\n")]; L = [x for x in L if x.startswith('"')]
    if len(L) < 2 or not L[-1].startswith("\"Total"): raise ValueError("tabela vazia ou cortada: " + str(L[-1:])[:120])
    p = [re.findall(r'"([^"]*)"|([^;]+)', x) for x in L]; p = [[a or b for a, b in x] for x in p]; d = pd.DataFrame(p[1:], columns=p[0])
    for c in d.columns[1:]: d[c] = pd.to_numeric(d[c].str.replace(".", "", regex=False).str.replace(",", ".", regex=False).replace("-", "0"), errors="raise")
    return d


def meses(sel): return [v for v, _ in sel["Arquivos"] if re.search(rf"{ANO}\d\d\.dbf$", v)]


def consulta(d, linha, coluna, inc, filtros=None, arq=None):
    s = form(d); arq = arq or meses(s); assert arq and (len(arq) == 12 or "cnes" in d), (d, arq); p = [("Linha", linha), ("Coluna", coluna)] + [("Incremento", i) for i in inc] + [("Arquivos", a) for a in arq]; f = filtros or {}
    assert all(k in s for k in f), f
    p += [(n, v) for n in s if n not in ("Linha", "Coluna", "Incremento", "Arquivos") and not n.startswith("listahidden") for v in f.get(n, ["TODAS_AS_CATEGORIAS__"])] + [("formato", "prn"), ("mostre", "Mostra")]
    b = urllib.parse.urlencode(p, encoding="latin1").encode(); c = CACHE / (hashlib.sha256(d.encode() + b).hexdigest()[:24] + ".txt")
    if not c.exists():
        for k in range(4):
            r = _abre(f"{BASE}tabcgi.exe?{d}", b)
            try: ler_prn(r); break
            except ValueError:
                if k == 3: raise
                time.sleep(5)
        t = c.with_suffix(".part"); t.write_text(r, encoding="latin1"); t.rename(c)
    return ler_prn(c.read_text(encoding="latin1"))


I2 = ["Internações", "Valor_total"]; HOSP, MUN = "SEstabelecimento", "Município"


def _id(d): return {t[:7]: v for v, t in form(d)[HOSP] if re.match(r"\d{7} ", t)}


def hospitais(uf):
    """Hospitais de um Estado com a cidade, o dono (esfera jurídica) e quem gere o contrato."""
    d = f"sih/cnv/qi{uf}.def"; t = consulta(d, "Estabelecimento", "Microrregião_IBGE", I2[:1]).iloc[:-1]; n = t.columns[0]; t = t.set_index(n); t = t[[c for c in t if c != "Total"]]
    mic = t.idxmax(axis=1); assert ((t > 0).sum(axis=1) <= 1).mean() > .97, uf; ids = _id(d); h = pd.DataFrame({"cnes": mic.index.str[:7], "hospital": mic.index.str[8:], "micro": mic.values, "intern": t.max(axis=1).values}); h = h[h.cnes.isin(ids) & (h.intern > 0)].copy()
    h["ordem"] = h.groupby("micro").cumcount(); L = {}
    muns = consulta(d, MUN, "Microrregião_IBGE", I2[:1]).iloc[:-1].set_index(MUN); muns = muns[[c for c in muns if c != "Total"]].idxmax(axis=1); unico = muns.reset_index().groupby(0)[MUN].agg(list)
    for m, g in h.groupby("micro"):
        if len(unico.get(m, [])) == 1: L.update({c: unico[m][0] for c in g.cnes})        # microrregião com uma só cidade com internação
    r = h[~h.cnes.isin(L)].copy(); r["ordem"] = r.groupby("micro").cumcount()
    G = [g for _, g in r.groupby("ordem")]; R = todos(lambda g: consulta(d, MUN, NA, I2[:1], {HOSP: [ids[c] for c in g.cnes]}), G, 4)
    for o, (g, x) in enumerate(zip(G, R)):
        x = x.iloc[:-1].copy(); x["micro"] = x[MUN].map(muns); assert not x.micro.duplicated().any(), (uf, o)
        y = g.merge(x, on="micro"); assert (y.intern == y["Internações"]).mean() > .97, (uf, o); L.update(y.set_index("cnes")[MUN].to_dict())
    h["municipio"] = h.cnes.map(L); h["cod6"] = pd.to_numeric(h.municipio.str[:6], errors="coerce")
    for c, k in (("Esfera_jurídica", "esfera"), ("Gestão", "gestao")):
        e = consulta(d, "Estabelecimento", c, I2[:1]).iloc[:-1].set_index("Estabelecimento"); e = e[[z for z in e if z != "Total"]]; h[k] = h.cnes.map(dict(zip(e.index.str[:7], e.idxmax(axis=1))))
    return h.drop(columns="ordem").assign(uf=uf.upper())


def todos(f, itens, n=3):
    with ThreadPoolExecutor(n) as ex: return list(ex.map(f, itens))


def _cod6(s): return pd.to_numeric(s.str[:6], errors="coerce").fillna(0).astype(int)     # 0 = município ignorado


def matriz(uf, h):
    """Internações por município de residência (linhas) em cada cidade com hospital do Estado, por gestor do contrato e complexidade."""
    d = f"sih/cnv/qr{uf}.def"; ids = _id(d); g = [(m, k, [ids[c] for c in x.cnes if c in ids]) for (m, k), x in h.dropna(subset=["cod6"]).assign(g=lambda t: t.gestao.str.startswith("Municipal").map({True: "municipal", False: "estadual"})).groupby(["cod6", "g"])]; g = [x for x in g if x[2]]
    def um(a):
        t = consulta(d, MUN, "Complexidade", I2[:1], {HOSP: a[2]})
        return None if t.empty else t.iloc[:-1].assign(destino=int(a[0]), gestao=a[1])
    S = [x for x in todos(um, g, 4) if x is not None]; M = pd.concat(S).fillna(0).rename(columns={MUN: "nome_origem", "Total": "internacoes", "Média complexidade": "media", "Alta complexidade": "alta"}); M["origem"] = _cod6(M.nome_origem)
    T = consulta(d, MUN, "Complexidade", I2[:1]).iloc[:-1].rename(columns={MUN: "nome", "Total": "internacoes", "Média complexidade": "media", "Alta complexidade": "alta"}); T["origem"] = _cod6(T.nome)
    q = consulta(f"sih/cnv/qi{uf}.def", MUN, "Complexidade", I2[:1]).iloc[:-1].rename(columns={MUN: "nome", "Total": "internacoes", "Média complexidade": "media", "Alta complexidade": "alta"}); q["destino"] = _cod6(q.nome)
    c = ["internacoes", "media", "alta"]; f = lambda x: x.reindex(columns=[k for k in ("origem", "destino", "gestao") if k in x] + c, fill_value=0).assign(uf=uf.upper()); return f(M), f(T), f(q)


def apac(uf):
    """Alta complexidade ambulatorial registrada em APAC: valor aprovado por residência (qb) e por atendimento (qa). O TabNet não cruza os dois."""
    S = []
    for lado, d in (("residencia", f"sia/cnv/qb{uf}.def"), ("atendimento", f"sia/cnv/qa{uf}.def")):
        f = {"SDocumento_registro": [v for v, t in form(d)["SDocumento_registro"] if "APAC -" in t]}; t = consulta(d, MUN, "Subgrupo_proced.", ["Valor_aprovado"], f).iloc[:-1]; g = lambda k: t[[c for c in t if c.startswith(k)]].sum(axis=1)
        S.append(pd.DataFrame({"cod6": _cod6(t[MUN]), "lado": lado, "oncologia": g("0304"), "nefrologia": g("0305") + g("0418"), "total": t["Total"], "uf": uf.upper()}))
    return pd.concat(S)


def leitos():
    """Leitos de internação do SUS por município e esfera jurídica do hospital (CNES, dezembro de 2024)."""
    t = consulta("cnes/cnv/leiintbr.def", MUN, "Esfera_Jurídica", ["Quantidade_SUS"], arq=["ltbr2412.dbf"]).iloc[:-1]; return t.assign(cod6=_cod6(t[MUN])).drop(columns=MUN)


def valores(): return consulta("sih/cnv/qrbr.def", "Complexidade", NA, I2)


def coletar():
    RAWD.mkdir(parents=True, exist_ok=True); ini = _now(); H = pd.concat([hospitais(u) for u in UFS]); H.to_parquet(RAWD / "sih_hospitais_2024.parquet", index=False); X = [matriz(u, H[H.uf == u.upper()]) for u in UFS]
    for n, k in (("sih_residencia_x_internacao_2024", 0), ("sih_total_por_residencia_2024", 1), ("sih_total_por_internacao_2024", 2)):
        p = RAWD / f"{n}.parquet"; pd.concat([x[k] for x in X]).to_parquet(p, index=False)
        _manif(p, "datasus_tabnet_sih", "sih/cnv/q[ir]<uf>.def", ini)
    for n, t, u in (("sih_valor_medio_2024", valores(), "sih/cnv/qrbr.def"), ("sia_apac_2024", pd.concat(todos(apac, UFS)), "sia/cnv/q[ab]<uf>.def"), ("cnes_leitos_sus_dez2024", leitos(), "cnes/cnv/leiintbr.def")):
        p = RAWD / f"{n}.parquet"; t.to_parquet(p, index=False); _manif(p, "datasus_tabnet_" + n[:4].strip("_"), u, ini)


def _manif(p, fonte, d, ini):
    _append(MANIFEST_FILE, {"fonte": fonte, "url": BASE + "tabcgi.exe?" + d, "arquivo": str(p.relative_to(config.ROOT)), "bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "http_status": 200, "acesso_utc": _now(), "inicio_utc": ini, "obs": "tabelas agregadas do TabNet de 2024, reunidas; consultas descritas em code/federa/fase4_datasus.py", "fase": "IV"})
