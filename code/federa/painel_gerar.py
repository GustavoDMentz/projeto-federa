"""Monta o painel: um arquivo único, para abrir direto no navegador, e a versão em partes, para publicar como página."""
from __future__ import annotations
import base64, datetime, json
from . import config, painel_dados as D

PASTA = config.ROOT / "code" / "federa" / "painel"
DEST = config.ROOT / "relatorios" / "painel"
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()


def gerar(hoje: datetime.date | None = None):
    hoje = hoje or datetime.date.today(); d = D.tabela(); linha = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    dados = {"municipios": D.municipios(d), "mapa": "[" + linha(D.mapa(d)) + "]\n", "textos": "[" + linha(D.textos()) + "]\n"}
    assert not any("</" in t for t in dados.values())
    html = (PASTA / "modelo.html").read_text(encoding="utf-8")
    html = html.replace("/*FONTE*/", base64.b64encode((PASTA / "manrope-latin.woff2").read_bytes()).decode()).replace("<!--DATA-->", f"{hoje.day} de {MESES[hoje.month - 1]} de {hoje.year}")
    pub = DEST / "publicacao"; pub.mkdir(parents=True, exist_ok=True)
    (DEST / "painel_federa.html").write_text(html.replace("<!--DADOS-->", "\n".join(f'<script type="application/json" id="d-{k}">{t}</script>' for k, t in dados.items())), encoding="utf-8")
    (pub / "index.html").write_text(html.replace("<!--DADOS-->", ""), encoding="utf-8")
    for k, t in dados.items(): (pub / f"{k}.json").write_text(t, encoding="utf-8")
    return d
