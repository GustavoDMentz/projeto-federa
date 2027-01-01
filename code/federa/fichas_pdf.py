"""Desenho das fichas municipais em PDF: duas páginas A4 por município, fontes padrão (arquivos de poucos KB)."""
from __future__ import annotations
import re, unicodedata
import pandas as pd
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas
from .fichas_dados import ANOS, ANOS_IDEB, DIMENSOES, ESTADOS

rl_config.useA85 = 0        # fluxo binário: arquivos 20% menores
W, H = A4; M = 34; X1 = W - M
INK, MUT, RULE, SOFT, TOPO, AZUL, CLARO = (HexColor(c) for c in ("#101418", "#56606a", "#dfe3e6", "#f3f5f6", "#ffd84a", "#2468b8", "#9cc4f2"))
N, B = "Helvetica", "Helvetica-Bold"
REPO = "github.com/GustavoDMentz/projeto-federa"
RANKS = [("r1", "1. IPS original"), ("r2", "2. Capacidade fiscal por habitante"), ("r3", "3. IPS, descontada a capacidade fiscal"), ("r6", "3b. Descontadas também as condições sociais"), ("r5", "5. Como o 3, com o uso regional de hospitais"), ("r4", "4. Eficiência técnica (não usar)")]
CEN = [("S2", "Regra atual, sem degraus"), ("P1", "Valor igual por habitante"), ("P2", "População, pobreza e necessidades"), ("P2c", "O mesmo, com metade do custo de escala"), ("P3d", "Metade do caminho até a linha anterior")]


def num(v, c=0):
    if pd.isna(v): return None
    v = round(v, 9); t = f"{abs(v):,.{c}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return ("-" if v < 0 and re.search("[1-9]", t) else "") + t
def sinal(v, c=1):
    t = num(v, c); return t if t is None or v < 0 or not re.search("[1-9]", t) else "+" + t
rs = lambda v: None if pd.isna(v) else "R$\u00a0" + num(v)
pct = lambda v, c=0: None if pd.isna(v) else num(v, c) + "%"
pos = lambda v: None if pd.isna(v) else num(v) + "ª"
def milhoes(v): return None if pd.isna(v) else num(v / 1e6, 1)
def reais(v): return f"R$\u00a0{num(v / 1e9, 2)} bilhões" if v >= 9.995e8 else f"R$\u00a0{num(v / 1e6, 1)} milhões"


def slug(nome, uf): return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", nome.replace("'", "").replace("’", "")).encode("ascii", "ignore").decode().lower()).strip("-") + "-" + uf.lower()


class Folha:
    """Cursor de desenho; `k` aumenta letras e espaços da página, para ocupar a folha inteira."""
    def __init__(s, c): s.c, s.y, s.k = c, H, 1
    def desce(s, v): s.y -= v * s.k
    def t(s, x, y, txt, f=N, z=8, cor=INK, d=False, cx=False):
        s.c.setFont(f, z * s.k); s.c.setFillColor(cor); (s.c.drawCentredString if cx else s.c.drawRightString if d else s.c.drawString)(x, y, txt)
    def ret(s, x, y, w, h, cor, r=0):
        s.c.setFillColor(cor); s.c.roundRect(x, y, w, h, r, 0, 1) if r else s.c.rect(x, y, w, h, 0, 1)
    def linha(s, y, x0=M, x1=X1, cor=RULE, e=.5): s.c.setStrokeColor(cor); s.c.setLineWidth(e); s.c.line(x0, y, x1, y)
    def texto(s, x, txt, larg, z=8, cor=INK, entre=1.32, marca=False):
        """Parágrafo com **negrito**; quebra por palavra."""
        z *= s.k; L, at, w = [], [], 0; x0 = x + 8 if marca else x; larg -= x0 - x; neg = False
        for p in re.split(r"(\*\*| )", txt):
            if p == "**": neg = not neg; continue
            if p == "": continue
            f = B if neg else N; l = stringWidth(p, f, z)
            if w + l > larg and p != " " and at:
                # volta até o último espaço, para não separar pontuação da palavra
                k = max((i for i, a in enumerate(at) if a[0] == " "), default=None); resto = at[k + 1:] if k is not None else []; L.append(at[:k] if k is not None else at); at = resto; w = sum(a[2] for a in at)
            if p == " " and not at: continue
            at.append((p, f, l)); w += l
        if at: L.append(at)
        for i, l in enumerate(L):
            s.y -= z * entre
            if marca and i == 0: s.ret(x + 1, s.y + z * .22, 2.6, 2.6, AZUL)
            o = s.c.beginText(x0, s.y); o.setFillColor(cor); f0 = None; buf = ""
            for p, f, _ in l:
                if f != f0:
                    if buf: o.textOut(buf); buf = ""
                    o.setFont(f, z); f0 = f
                buf += p
            o.textOut(buf); s.c.drawText(o)
    def secao(s, txt, sub="", folga=17, x=M):
        s.desce(folga); s.t(x, s.y, txt, B, 10.5)
        if sub: s.t(x + stringWidth(txt, B, 10.5 * s.k) + 7, s.y, sub, N, 7.2, MUT)
        s.desce(5)
    def cab(s, cols, z=7):
        s.desce(8)
        for x, t in cols: s.t(x, s.y, t, N, z, MUT, d=x > M)
        s.desce(3.5); s.linha(s.y, cor=MUT)
    def reg(s, rot, cols, alt=12.2, z=8, neg=(0,), nada="sem dado", x0=M, x1=X1):
        s.desce(alt); b = s.y + 3.8 * s.k; s.t(x0, b, rot, N, z)
        for i, (x, t) in enumerate(cols): s.t(x, b, nada if t is None else t, B if i in neg and t is not None else N, z if t is not None else z - .8, INK if i in neg and t is not None else MUT, d=True)
        s.linha(s.y, x0, x1)


def ficha(c: Canvas, x, an, ideb, med, falta, marcador=None):
    """Desenha a ficha de um município (linha `x` da tabela) em duas páginas."""
    F = Folha(c); porte = x.porte if isinstance(x.porte, str) else None; mp = med.loc[porte] if porte else pd.Series(float("nan"), med.columns); br = med.loc["Brasil"]
    de_porte = f"Mediana, {porte} hab." if porte else "Mediana do porte"
    def topo(pag):
        h = 74 if pag == 1 else 34; F.ret(0, H - h, W, h, TOPO)
        if pag == 1:
            if marcador: c.bookmarkPage(marcador); c.addOutlineEntry(x.nome, marcador, 1, 1)
            F.t(M, H - 38, x.nome, B, 23 if len(x.nome) < 26 else 19); F.t(M, H - 56, " · ".join([ESTADOS[x.uf], f"Região {x.regiao}", *(["Capital"] if x.capital else []), f"Código IBGE {x.Index}"]), N, 9)
            F.t(X1, H - 27, "FICHA MUNICIPAL", B, 8, d=True); F.t(X1, H - 38, "Projeto Federa", N, 8, d=True)
        else: F.t(M, H - 22, f"{x.nome}/{x.uf}", B, 12); F.t(X1, H - 22, "Ficha municipal · Projeto Federa", N, 8, d=True)
        F.y = H - h
        F.linha(30); F.t(M, 20, "Descreve população, contas e indicadores. Não mostra irregularidade nem mede a qualidade da gestão.", N, 7, MUT); F.t(X1, 20, f"{pag} de 2", N, 7, MUT, d=True)
    topo(1); F.k = K1P

    # --- em resumo
    F.desce(8); R = []
    if pd.notna(x.fpm):
        R.append(f"**FPM:** {reais(x.fpm)} em 2025, ou **{rs(x.fpm_hab)} por morador**." + (f" Na cidade mediana de mesmo porte são {rs(mp.fpm_hab)}; no país, {rs(br.fpm_hab)}." if porte else f" No município mediano do país são {rs(br.fpm_hab)}."))
    if pd.notna(x.dep_transf): R.append(f"**Dependência:** transferências somam **{pct(x.dep_transf)}** da receita corrente." + (f" Na cidade mediana de mesmo porte, {pct(mp.dep_transf)}." if porte else f" No município mediano do país, {pct(br.dep_transf)}."))
    if pd.notna(x.ips): R.append(f"**Progresso social:** nota **{num(x.ips, 2)}** no IPS, de 0 a 100. No país, ela pode estar em qualquer ponto entre a {pos(x.r1i)} e a {pos(x.r1s)} posição.")
    if pd.notna(x.int_fora): R.append(f"**Hospitais:** **{pct(x.int_fora)}** das internações de moradores pelo SUS em 2024 foram em outra cidade.")
    for t in R: F.texto(M, t, X1 - M, 9, marca=True, entre=1.38); F.desce(2)

    # --- moradores e dinheiro
    C = [388, 462, X1]; cab = [(M, ""), (C[0], "Cidade"), (C[1], de_porte if len(de_porte) < 22 else "Mediana do porte"), (C[2], "Mediana do país")]
    F.secao("Quem mora", f"Censo 2022. Porte: {porte} habitantes" if porte else "Instalado em 2025, sem dados do Censo 2022", folga=15); F.cab(cab)
    def l(rot, k, f): F.reg(rot, [(C[0], f(getattr(x, k))), (C[1], f(mp[k]) or "-"), (C[2], f(br[k]))])
    F.reg("População: Censo 2022 e estimativa de 2025", [(C[0], f"{num(x.pop22) or 'sem dado'} e {num(x.pop25)}")])
    l("Habitantes por km²", "densidade", lambda v: num(v, 1)); l("Moradores em área urbana", "urbana", lambda v: pct(v, 1))
    F.reg("Até 14 anos; 65 anos ou mais", [(C[i], ("-" if i else None) if pd.isna(a) else f"{pct(a, 1)}; {pct(b, 1)}") for i, (a, b) in enumerate([(x.jovens, x.idosos), (mp.jovens, mp.idosos), (br.jovens, br.idosos)])])
    l("Renda domiciliar média por pessoa, por mês", "renda", rs); l("Vivem com até meio salário mínimo por pessoa", "pobreza", lambda v: pct(v, 1)); l("PIB por habitante, média de 2019 a 2022", "pib", rs)
    anos = "Sem contas de prefeitura" if not x.anos_pc else "Só o ano de 2025" if x.Index == 5101837 else "Média de 2019 a 2025, sem 2023" if x.anos_pc == 6 else f"Média dos {num(x.anos_pc)} anos com dado, de 2019 a 2025"
    F.secao("Dinheiro da prefeitura", "Por habitante, em reais de 2025. " + anos, folga=15); F.cab(cab)
    l("FPM creditado, só 2025", "fpm_hab", rs); l("Receita corrente", "receita", rs); l("    Tributos próprios", "tributos", rs); l("    Transferências correntes", "transf", rs)
    l("Capacidade fiscal: tributos e transferências, menos o Fundeb", "capacidade", rs); l("Transferências sobre a receita corrente", "dep_transf", lambda v: pct(v, 1)); l("FPM bruto sobre a receita corrente", "dep_fpm", lambda v: pct(v, 1))
    l("Despesa total", "gasto", rs); l("    Saúde", "saude", rs); l("    Educação", "educ", rs); l("    Administração e Câmara", "admleg", rs); l("Pessoal, dentro da despesa total", "pessoal", rs); l("Investimentos, dentro da despesa total", "invest", rs)

    # --- ano a ano
    A = [118, 190, 254, 336, 402, 488, X1]
    F.secao("Ano a ano", "Milhões de reais de 2025 e reais por habitante", folga=15); F.desce(8)
    for xx, t in ((A[2], "FPM creditado"), (A[4], "Receita corrente"), (A[6], "Despesa total")): F.t(xx, F.y, t, B, 7.4, d=True)
    F.desce(1); F.cab([(M, "Ano"), (A[0], "População")] + [(a, t) for a, t in zip(A[1:], ["R$ milhões", "por hab."] * 3)])
    for ano in ANOS:
        r = an.loc[ano]; s = r.situacao
        cols = [(A[0], num(r["pop"]) or "-"), (A[1], milhoes(r.fpm) or "-"), (A[2], num(r.fpm_hab) or "-")]
        if s: F.reg(str(ano), cols, neg=()); F.t(X1, F.y + 3.8 * F.k, s, N, 7.2, MUT, d=True)
        else: F.reg(str(ano), cols + [(A[3], milhoes(r.rec) or "-"), (A[4], num(r.rec_hab) or "-"), (A[5], milhoes(r.desp) or "-"), (A[6], num(r.desp_hab) or "-")], neg=())
    F.desce(2); F.texto(M, "O IBGE não publicou população para 2023, por isso não há valor por habitante nesse ano. O FPM creditado já vem sem a parcela retida para o Fundeb.", X1 - M, 7, MUT)
    if isinstance(x.coef_sit, str):
        faixa = f"Coeficiente do FPM em 2025: {num(x.coef, 1)}, pela população de {num(x.coef_pop)} habitantes" + {"acima da regra (proteção ou decisão judicial)": ". O valor pago foi maior que o da tabela, por proteção prevista em lei ou decisão judicial", "reserva (não comparável)": ". Cidade deste porte recebe também da Reserva do fundo"}.get(x.coef_sit, "") + "."
        F.texto(M, faixa, X1 - M, 7, MUT)
    elif x.capital and pd.notna(x.fpm): F.texto(M, "As capitais dividem 10% do FPM por regra própria, com a população e a renda por habitante do Estado.", X1 - M, 7, MUT)
    assert F.y > 32, ("página 1", x.nome, F.y)
    c.showPage(); F.k = 1; topo(2); F.k = K2P

    # --- IPS
    F.secao("Progresso social", "IPS Brasil 2026, de 0 a 100. Barra: a cidade. Traço: " + (f"cidade mediana de {porte} habitantes" if porte else "município mediano do país"), folga=16)
    ref = mp if porte else br
    if pd.isna(x.ips): F.texto(M, "Sem nota no IPS Brasil 2026.", X1 - M, 8, MUT)
    else:
        lc = (X1 - M - 2 * 16) / 3; y0 = F.y - 6 * F.k
        for i, (nd, cs) in enumerate(DIMENSOES):
            xx = M + i * (lc + 16); F.y = y0
            for j, (rot, k) in enumerate([(nd, f"d{i}")] + [(n, f"d{i}c{j}") for j, n in enumerate(cs)]):
                v, m = getattr(x, k), ref[k]; F.desce(9.5); F.t(xx, F.y, rot, B if j == 0 else N, 7.6); F.t(xx + lc, F.y, num(v, 1), B, 7.6, d=True); F.desce(7.5)
                F.ret(xx, F.y, lc, 4.6, SOFT); F.ret(xx, F.y, max(lc * v / 100, .5), 4.6, AZUL if j == 0 else CLARO); F.ret(xx + lc * m / 100 - .7, F.y - 1.6, 1.4, 7.8, INK); F.desce(3.5)
        F.desce(1)

    # --- rankings
    F.secao("Onde a cidade pode estar nos rankings", "Intervalo de 95%. A 1ª posição fica à esquerda", folga=16); K0, K1 = 236, 362; F.cab([(M, "Ranking"), (424, "País: posição"), (492, "intervalo"), (X1, "no Estado")]); F.t(K0, F.y + 3.5, "1ª", N, 7, MUT); F.t(K1, F.y + 3.5, "última", N, 7, MUT, d=True)
    for k, rot in RANKS:
        p, a, b, n = (getattr(x, k + t) for t in ("", "i", "s", "n")); ui, us = (getattr(x, k + "ui", None), getattr(x, k + "us", None))
        if pd.isna(p): F.reg(rot, [(X1, "fora deste ranking")], neg=()); continue
        u = "-" if ui is None or pd.isna(ui) else f"{num(ui)}ª a {num(us)}ª"; F.reg(rot, [(424, pos(p)), (492, f"{num(a)}ª a {num(b)}ª"), (X1, u)], neg=(1,), nada="-")
        esc = lambda v: K0 + (K1 - K0) * (v - 1) / (n - 1); y = F.y + 4 * F.k; F.ret(K0, y, K1 - K0, 4.6, SOFT); F.ret(esc(a), y, max(esc(b) - esc(a), 2), 4.6, CLARO); F.ret(esc(p) - .8, y - 1.6, 1.6, 7.8, INK)
    F.desce(2); nota = "Leia o intervalo, nunca a posição sozinha."
    if pd.notna(x.r1) and not x.r1i <= x.r1 <= x.r1s: nota += " No IPS original, a posição publicada ficou fora do intervalo: em cidade pequena, poucos casos raros, ou nenhum, pesam muito na nota."
    nota += " O ranking 4 não separa as cidades (96% ficam sem posição definida) e não serve para apontar nenhuma. O 3b não tem versão por Estado."
    F.texto(M, nota, X1 - M, 7, MUT)
    if pd.notna(x.par_dif):
        F.desce(3); que = {"acima das parecidas": "fica **acima** delas", "abaixo das parecidas": "fica **abaixo** delas", "sem diferença clara": "**não há diferença clara** em relação a elas"}[x.par_sit]
        F.texto(M, f"**Comparada com as 15 cidades mais parecidas** em população, renda, pobreza, idade e capacidade fiscal, {que} no IPS: {sinal(x.par_dif)} ponto{'s' if abs(x.par_dif) >= 1.95 else ''}, com intervalo de {sinal(x.par_inf)} a {sinal(x.par_sup)}." + (" A comparação é fraca: há poucas cidades de fato parecidas." if x.par_fraca else ""), X1 - M, 8)
        F.texto(M, "São elas: " + x.parecidas.replace("; ", ", ") + ".", X1 - M, 7, MUT)

    # --- duas colunas: serviços fora | Ideb
    meio = (M + X1) / 2; y0 = F.y; e1 = meio - 10; F.secao("Serviços em outras cidades", folga=16)
    d2 = lambda rot, v, m=None: F.reg(rot, [(e1 - 52, v), (e1, m or "-")], x1=e1, nada="sem dado")
    F.desce(8); F.t(e1 - 52, F.y, "Cidade", N, 7, MUT, d=True); F.t(e1, F.y, "Med. do porte", N, 7, MUT, d=True); F.desce(3.5); F.linha(F.y, M, e1, MUT)
    d2("Internações do SUS fora", pct(x.int_fora), pct(mp.int_fora)); d2("    Só alta complexidade", pct(x.alta_fora), pct(mp.alta_fora))
    d2("Trabalham fora", pct(x.trab_fora), pct(mp.trab_fora)); d2("Cursam faculdade fora", pct(x.sup_fora), pct(mp.sup_fora))
    F.desce(2)
    if isinstance(x.destino, str):
        fora = x.destino[-2:] != x.uf; km = "" if pd.isna(x.destino_km) else f", a {num(x.destino_km)} km em linha reta"
        F.texto(M, f"Principal destino de quem se interna fora: {x.destino}{km}, com {pct(x.destino_pct)} dos casos." + (" O destino em outro Estado é estimado e pode estar errado." if fora else ""), e1 - M, 7.4, MUT)
        if x.int_na_cidade == 0: F.texto(M, "Nenhuma internação pelo SUS foi registrada na cidade em 2024.", e1 - M, 7.4, MUT)
        else: F.texto(M, f"Nos hospitais da cidade, {pct(x.int_de_fora)} das internações foram de gente de fora.", e1 - M, 7.4, MUT)
    F.texto(M, "Internações: SUS, 2024. Trabalho e estudo: Censo 2022.", e1 - M, 7, MUT); ya = F.y

    F.y = y0; xb = meio + 10; F.secao("Escolas: Ideb", "Anos iniciais e finais do fundamental, 0 a 10", folga=16, x=xb); L = [X1 - 27 * (5 - i) for i in range(6)]; F.desce(8)
    for xx, a in zip(L, ANOS_IDEB): F.t(xx, F.y, str(a), N, 7, MUT, d=True)
    F.desce(3.5); F.linha(F.y, xb, X1, MUT)
    for et, r1 in (("iniciais", "Iniciais"), ("finais", "Finais")):
        for rede, r2 in (("Pública", "rede pública"), ("Municipal", "só municipal")):
            v = [float("nan")] * 6 if ideb is None else [ideb.get((et, rede, a), float("nan")) for a in ANOS_IDEB]
            F.reg(f"{r1}, {r2}", [(xx, num(t, 1) or "-") for xx, t in zip(L, v)], x0=xb, neg=(5,), z=7.6)
    F.desce(2); F.texto(xb, "Traço: o Inep não tem nota para essa rede no ano. Em 2021, a pandemia mudou a aprovação e reduziu os alunos na prova.", X1 - xb, 7.4, MUT); F.y = min(F.y, ya)

    # --- outras regras
    if pd.notna(x.P1):
        F.secao("Se a regra do FPM fosse outra", "Simulação com o total de 2025. Não é previsão nem proposta", folga=16); Z = [300, 372, 446, X1]
        F.cab([(M, "Regra"), (Z[0], "R$ milhões"), (Z[1], "R$ por hab."), (Z[2], "Mudança no FPM"), (X1, "Efeito na receita")]); F.reg("FPM de 2025, como foi pago", [(Z[0], milhoes(x.fpm)), (Z[1], num(x.fpm_hab)), (Z[2], "-"), (Z[3], "-")], neg=())
        for k, rot in CEN: F.reg(rot, [(Z[0], milhoes(getattr(x, k))), (Z[1], num(getattr(x, k) / x.pop25)), (Z[2], pct_s(getattr(x, k + "_dif"))), (Z[3], pct_s(getattr(x, k + "_rec")))], neg=(2,), nada="sem cálculo")
        if pd.notna(x.sorteios): F.desce(2); F.texto(M, f"Em 4 mil sorteios de pesos para população, pobreza, necessidades e custo de escala, a cidade receberia mais que hoje em {pct(x.sorteios, 1)} deles. Custo de escala é o gasto extra por morador medido nas cidades pequenas. Nenhuma regra cria dinheiro: o que uma cidade ganha, outra perde.", X1 - M, 7, MUT)

    # --- cuidados, faltas e fontes
    F.secao("Antes de usar", folga=15); Q = []
    if pd.notna(x.pop22) and x.pop22 <= 5000: Q.append("**Cidade pequena, nota instável.** Um caso a mais de violência ou de morte já muda a nota do IPS.")
    dentro = 8500 <= x.pop25 <= 61000 and not x.capital
    Q.append("**FPM a mais melhora a cidade?** " + ("O estudo só testa isso em cidades de cerca de 8,5 a 61 mil habitantes, faixa em que esta se encontra. O resultado é uma média do grupo, não desta cidade." if dentro else "Esta cidade está fora da faixa testada, de cerca de 8,5 a 61 mil habitantes do interior. Os resultados causais do estudo não valem para ela."))
    if not porte or x.porte in ("até 5 mil", "5 a 10,2 mil", "10,2 a 20 mil"): Q.append("**Gastar mais por morador não é prova de desperdício.** O estudo não separa custo de ser pequena, dinheiro disponível e necessidade.")
    Q.append("**Contas declaradas pela prefeitura,** sem auditoria. **Medianas:** a cidade do meio da lista, entre as que têm o dado.")
    for t in Q: F.texto(M, t, X1 - M, 7.6, marca=True)
    F.desce(3); F.texto(M, "**O que falta nesta ficha.** " + ("Nenhuma lacuna própria desta cidade." if not falta else " ".join(f"{a[0].upper() + a[1:]}: {b}." for a, b in falta)) + " Os 57 indicadores do IPS ficam fora em todas, porque o site reserva os direitos.", X1 - M, 7.6)
    F.desce(3); F.texto(M, f"**Fontes.** Tesouro Nacional (FPM e SICONFI), IBGE, TCU, Ministério da Saúde, Inep e IPS Brasil 2026, reunidos no Projeto Federa, versão {VERSAO}. {REPO}. Texto em CC BY 4.0 e dados em ODbL 1.0: use e cite o projeto e a fonte original.", X1 - M, 7, MUT)
    assert F.y > 32, ("página 2", x.nome, F.y)
    c.showPage(); return F.y


VERSAO, K1P, K2P = "sem data", 1.2, 1.1
def pct_s(v): return None if pd.isna(v) else sinal(v, 1) + "%"


def novo(caminho, titulo, **k):
    c = Canvas(str(caminho), pagesize=A4, pageCompression=1, invariant=1, lang="pt-BR"); c.setTitle(titulo); c.setAuthor("Projeto Federa"); c.setSubject("Ficha municipal"); return c


def indice(c: Canvas, uf, nomes: list[tuple[str, str]]):
    """Índice clicável do caderno de um Estado; devolve o número de páginas."""
    col, lin, z = 3, 58, 8.6; por = col * lin; lc = (X1 - M) / col; total = -(-len(nomes) // por)
    for p in range(total):
        F = Folha(c); F.ret(0, H - 74, W, 74, TOPO); F.t(M, H - 38, ESTADOS[uf], B, 23); F.t(M, H - 56, f"Fichas de {num(len(nomes))} município{'s' if len(nomes) > 1 else ''}. Toque em um nome para abrir a ficha.", N, 9); F.t(X1, H - 27, "CADERNO DE FICHAS", B, 8, d=True); F.t(X1, H - 38, "Projeto Federa", N, 8, d=True)
        if p == 0: c.bookmarkPage("indice"); c.addOutlineEntry("Índice", "indice", 0, 0); c.addOutlineEntry("Municípios", "indice", 0, 1)
        for i, (n, m) in enumerate(nomes[p * por:(p + 1) * por]):
            x, y = M + (i // lin) * lc, H - 96 - (i % lin) * 12; F.t(x, y, n, N, z if stringWidth(n, N, z) < lc - 6 else z - 1.4, AZUL); c.linkRect("", m, (x, y - 3, x + lc - 6, y + 9), relative=0, Border="[0 0 0]")
        F.t(X1, 20, f"Índice, {p + 1} de {total}", N, 7, MUT, d=True); c.showPage()
    return total
