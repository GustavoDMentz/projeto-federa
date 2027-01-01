"""Testes das fichas municipais: lê o texto de cada PDF e compara com as tabelas das fases em CSV, sem usar o código que gera as fichas.
Uso: python3 -I code/tests/test_fichas.py [pasta das fichas]      (precisa do pdftotext, do poppler; cerca de um minuto)"""
import json, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd

R = Path(__file__).resolve().parents[2]; P = R / "processed"; S = Path(sys.argv[1]) if len(sys.argv) > 1 else R / "relatorios" / "fichas"
NOMES = "cod_ibge"
csv = lambda f, n, **k: pd.read_csv(P / (f"fase{f}/{n}.csv" if f else f"{n}.csv"), low_memory=False, **k)
NADA = {"sem dado", "sem cálculo", "-"}


def br(v, c=0, pre="", suf="", mais=False):
    if pd.isna(v): return None
    v = round(v, 9); t = format(abs(v), f",.{c}f").translate(str.maketrans(",.", ".,")); zero = not re.search("[1-9]", t)
    return pre + ("" if zero else "-" if v < 0 else "+" if mais else "") + t + suf


def esperado():
    """Para cada cidade, {rótulo da linha: [valores]} e {ano: [valores]}, refeitos a partir dos CSV."""
    b, q, i, f, c, s, r = (csv(*a).set_index(NOMES) for a in ((0, "base_municipal_consolidada"), (5, "quadro_municipios"), (2, "indicadores_municipais"), (7, "fpm_municipios"), (2, "cenarios_municipios"), (4, "sih_municipios"), (4, "base_regional")))
    fpm = f.fpm_A_atual.reindex(q.index); pop = i.pop2025.reindex(q.index); d = pd.DataFrame(index=q.index); M = {}
    def m(rot, v, c=0, pre="", suf=""): d[rot] = v.reindex(q.index).astype(float); M[rot] = (c, pre, suf)
    m("Habitantes por km²", b.densidade_hab_km2, 1); m("Moradores em área urbana", 100 * b.pop_urbana_2022 / b.pop_censo2022, 1, suf="%"); m("Renda domiciliar média por pessoa, por mês", b.renda_dom_pc_media_2022, pre="R$ ")
    m("Vivem com até meio salário mínimo por pessoa", 100 * b.share_renda_pc_ate_1_2_sm_2022, 1, suf="%"); m("PIB por habitante, média de 2019 a 2022", b.pib_real_pc__media_2019_2025, pre="R$ "); m("FPM creditado, só 2025", fpm / pop, pre="R$ ")
    for rot, k in {"Receita corrente": "rec_corrente_bruta", "Tributos próprios": "rec_tributaria_propria", "Transferências correntes": "rec_transf_correntes", "Despesa total": "desp_total_exceto_intra_liq", "Saúde": "desp_f10_saude_liq", "Educação": "desp_f12_educacao_liq",
                   "Administração e Câmara": "admleg", "Pessoal, dentro da despesa total": "desp_pessoal_liq", "Investimentos, dentro da despesa total": "desp_investimentos_liq"}.items(): m(rot, i[k + "_pc_m"], pre="R$ ")
    m("Capacidade fiscal: tributos e transferências, menos o Fundeb", q.capacidade, pre="R$ "); m("Transferências sobre a receita corrente", 100 * i.dep_transf, 1, suf="%"); m("FPM bruto sobre a receita corrente", 100 * i.dep_fpm, 1, suf="%")
    dois = {"Internações do SUS fora": 100 - 100 * s.na_propria_cidade / s.internacoes_residentes, "Só alta complexidade": 100 - 100 * s.alta_na_propria / s.alta_residentes, "Trabalham fora": 100 * r.trab_fora_2022 / r.ocupados_2022, "Cursam faculdade fora": 100 * r.est_superior_fora_2022 / r.est_superior_2022}
    for k, v in dois.items(): m(k, v, suf="%")
    por, pais = d.groupby(q.porte).median(), d.median(); L = {x: {} for x in q.index}
    for rot, (cs, pre, suf) in M.items():
        g = lambda v: br(v, cs, pre, suf); P2, B = {k: g(v) for k, v in por[rot].items()}, g(pais[rot])
        for x, v, p in zip(d.index, d[rot], q.porte): L[x][rot] = [g(v), P2.get(p)] + ([] if rot in dois else [B])
    # IPS
    for k in [k for k in b.columns if k.startswith("ips26__") and "Índice" not in k and "ligacao" not in k]:
        for x, v in b[k].items(): L[x][k[7:]] = [br(v, 1)]
    for x, v in b["ips26__Índice de Progresso Social"].items(): L[x]["nota"] = [br(v, 2)]
    # rankings
    for n, rot in {1: "1. IPS original", 2: "2. Capacidade fiscal por habitante", 3: "3. IPS, descontada a capacidade fiscal", 5: "5. Como o 3, com o uso regional de hospitais", 4: "4. Eficiência técnica (não usar)"}.items():
        N, E = csv(5, f"ranking_{n}_nacional").set_index(NOMES), csv(5, f"ranking_{n}_estadual").set_index(NOMES)
        for x, t in N[["posicao", "pos_inf", "pos_sup"]].iterrows():
            e = E.loc[x] if x in E.index else None; L[x][rot] = [br(t.posicao, suf="ª"), f"{br(t.pos_inf)}ª a {br(t.pos_sup)}ª", None if e is None else f"{br(e.pos_uf_inf)}ª a {br(e.pos_uf_sup)}ª"]
        if n == 3:
            for x, t in N.dropna(subset=["posicao_com_condicoes"]).iterrows(): L[x]["3b. Descontadas também as condições sociais"] = [br(t.posicao_com_condicoes, suf="ª"), f"{br(t.pos_inf_com_condicoes)}ª a {br(t.pos_sup_com_condicoes)}ª", None]
    # regras do FPM
    rec = f.rec_corrente_bruta_r; tem = f.pobreza22.notna()
    for rot, v in {"Regra atual, sem degraus": c.S2_sem_degraus, "Valor igual por habitante": f.fpm_P1_por_habitante, "População, pobreza e necessidades": f.fpm_P2_necessidades.where(tem), "O mesmo, com metade do custo de escala": f.fpm_P2c_meia_escala.where(tem), "Metade do caminho até a linha anterior": f.fpm_P3_metade.where(tem)}.items():
        for x in f.index: L[x][rot] = [br(v[x] / 1e6, 1), br(v[x] / f.pop2025[x]), br(100 * v[x] / fpm[x] - 100, 1, suf="%", mais=True), br(100 * (v[x] - fpm[x]) / rec[x], 1, suf="%", mais=True)]
    # ano a ano: o FPM sai dos 12 meses do Tesouro, e as contas, da declaração, sem os anos da lista de anômalas
    p = csv(0, "painel_municipal_anual").set_index([NOMES, "ano"]); fat = pd.read_csv(R / "interim/ipca_fatores_anuais.csv").set_index("ano").fator_para_base
    mm = csv(2, "fpm_mensal_2018_2026"); mm = mm[mm.ano.between(2019, 2025)].groupby([NOMES, "ano"]).fpm_creditado.agg(["sum", "size"]); an = csv(2, "declaracoes_anomalas_excluidas"); ruim = set(zip(an.cod_ibge, an.ano)); A = {}
    mm = mm["sum"].where(mm["size"] == 12).to_dict()
    for (x, a), po, re_, de in zip(p.index, p.populacao, p.rec_corrente_bruta, p.desp_total_exceto_intra_liq):
        fa = fat[a]; fp = mm.get((x, a), float("nan")) * fa; v = [br(po), br(fp / 1e6, 1), br(fp / po)]
        v += ["fora do padrão"] if (x, a) in ruim else ["sem contas"] if pd.isna(re_) and pd.isna(de) else [br(re_ * fa / 1e6, 1), br(re_ * fa / po), br(de * fa / 1e6, 1), br(de * fa / po)]; A[x, a] = v
    # Ideb
    i = pd.read_parquet(P / "novos_dados/ideb_longo.parquet"); i = {(int(a), b, c, int(d)): v for a, b, c, d, v in zip(i.cod_ibge, i.etapa, i.rede, i.ano, i.ideb)}
    for x in q.index:
        for e, t in (("iniciais", "Iniciais"), ("finais", "Finais")):
            for rd, t2 in (("Pública", "rede pública"), ("Municipal", "só municipal")): L[x][f"{t}, {t2}"] = [br(i.get((x, e, rd, a), float("nan")), 1) for a in range(2015, 2026, 2)]
    par = csv(5, "cidades_parecidas").set_index(NOMES); frases = {x: [f"{br(t.diferenca, 1, mais=True)} ponto", f"intervalo de {br(t.ic_inf, 1, mais=True)} a {br(t.ic_sup, 1, mais=True)}.", t.parecidas.replace("; ", ", ") + "."] for x, t in par.iterrows()}
    for x in q.index:
        frases.setdefault(x, []); t = s.loc[x] if x in s.index else None
        if t is not None: frases[x] += [f"interna fora: {t.principal_destino}, a {br(t.km_principal)} km em linha reta, com {br(t.pct_principal)}% dos casos."]
        if pd.notna(fpm[x]): frases[x].append(f"ou {br(fpm[x] / pop[x], pre='R$ ')} por morador.")
        frases[x].append(f"{br(q.pop_censo2022[x]) or 'sem dado'} e {br(pop[x])}")
    return q, L, A, frases


def confere(t):
    """Compara uma ficha; devolve os erros e quantos valores conferiu."""
    x, nome, arq, linhas, anos, frases = t; txt = subprocess.run(["pdftotext", "-layout", arq, "-"], capture_output=True, text=True, check=True).stdout.replace("\u00a0", " "); corrido = re.sub(r"\s+", " ", txt)
    E, n = [], 0
    if txt.count("\f") != 2: E.append("não tem duas páginas")
    if nome not in txt or str(x) not in txt: E.append("nome ou código")
    T = [l.replace("\f", "") for l in txt.splitlines()]; VAL = r"(?:R\$ )?[-+]?\d[\d.,]*[%ª]?(?: a \d[\d.]*ª)?|sem dado|sem cálculo|fora deste ranking|-(?=\s|$)"
    def linha(rot, k):
        for l in T:
            j = re.search(r"(?:^|\s{2})" + re.escape(rot) + r"(?=\s)", l)
            if j:
                v = re.findall(VAL, l[j.end():])
                if len(v) >= k: return v[:k]
        return None
    for rot, v in linhas.items():
        if rot == "nota":
            ok = v[0] is None and "Sem nota no IPS" in corrido or f"nota {v[0]} no IPS" in corrido
        else:
            a = linha(rot, len(v)); ok = a is not None and all((y in NADA) if w is None else y == w for y, w in zip(a, v))
            if a is None and v == [None] and "Sem nota no IPS" in corrido: ok = True
        n += len(v)
        if not ok: E.append((rot, v, None if rot == "nota" else a))
    for a, v in anos.items():
        l = next((l for l in T if re.match(rf"{a}\s", l)), ""); n += len(v)
        if v[-1] in ("fora do padrão", "sem contas"): w = re.findall(VAL, l[4:])[:3]; ok = l.endswith(("fora do padrão",) if v[-1][0] == "f" else ("sem declaração", "ainda não existia")); v = v[:3]
        else: w = re.findall(VAL, l[4:]); ok = len(w) == 7
        if not ok or any((y not in NADA) if z is None else y != z for y, z in zip(w, v)): E.append((a, v, l))
    for s in frases:
        n += 1
        if s.replace(" ", "") not in corrido.replace(" ", ""):
            # texto em duas colunas: as palavras aparecem, mas intercaladas com a coluna vizinha
            if not all(w in corrido for w in s.split()): E.append(("frase", s))
    return x, E, n


if __name__ == "__main__":
    q, L, A, fr = esperado(); D = re.search(r"const D=(\[.*?\]),E=", (S / "indice.html").read_text(encoding="utf-8"), re.S); ind = json.loads(D[1]); nome = {(a, b): x for x, a, b in zip(q.index, q.municipio, q.uf)}; anos = {}
    for (x, a), v in A.items(): anos.setdefault(x, {})[a] = v
    assert len(ind) == 5571 and {(a, b) for a, b, _ in ind} == set(nome), "índice incompleto"; assert len(list((S / "fichas").rglob("*.pdf"))) == 5571
    links = {(u.stem, a, n) for u in (S / "estados").glob("*.md") for n, a in re.findall(r"\[([^]]+)\]\(\.\./fichas/../([^)]+)\.pdf\)", u.read_text(encoding="utf-8"))}; assert links == {(b, c, a) for a, b, c in ind}, "listas por Estado"
    for u, g in q.groupby("uf") if (S / "cadernos").exists() else []:                     # caderno: índice de 174 nomes por página e duas páginas por cidade
        pg = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", str(S / "cadernos" / f"caderno-{u.lower()}.pdf")], capture_output=True, text=True, check=True).stdout)[1]); assert pg == 2 * len(g) + -(-len(g) // 174), (u, pg)
    for i, r in {1: "1. IPS original", 2: "2. Capacidade fiscal por habitante"}.items(): assert sum(r in v for v in L.values()) == {1: 5570, 2: 5569}[i]
    T = [(nome[a, b], a, str(S / "fichas" / b / f"{c}.pdf"), L[nome[a, b]], anos[nome[a, b]], fr[nome[a, b]]) for a, b, c in ind]
    with ProcessPoolExecutor() as ex: res = list(ex.map(confere, T, chunksize=40))
    ruins = [(x, e) for x, e, _ in res if e]
    for x, e in ruins[:12]: print(x, q.municipio[x], e[:4])
    print(f"{len(res)} fichas, {sum(n for *_, n in res):,} valores conferidos, {len(ruins)} fichas com diferença"); sys.exit(bool(ruins))
