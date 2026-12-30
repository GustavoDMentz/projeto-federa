"""Testes das correções C19 (Rais e deslocamento) e C20 (Ideb por ano).
Uso: python3 -I code/tests/test_novos_dados.py"""
import hashlib, re, sys, traceback, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "novos_dados")); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from federa import config

N = config.PROCESSED / "novos_dados"; csv = lambda n: pd.read_csv(N / f"{n}.csv"); DOC = config.ROOT / "docs" / "auditoria" / "novos_dados"; md = lambda f: (config.ROOT / f).read_text(encoding="utf-8")


def test_C20_ideb_e_integro():
    d = pd.read_parquet(N / "ideb_longo.parquet"); q = d.dropna(); assert not d.duplicated(["cod_ibge", "rede", "etapa", "ano"]).any() and d.cod_ibge.nunique() == 5570 and len(q) == 271499
    assert ((q.ideb - q.nota * q.rendimento).abs() < .051).all() and q.ideb.between(0, 10).all() and q.rendimento.between(0, 1).all()


def test_C20_resultado_principal_se_repete_e_recupera_efeito_plantado():
    import ideb_fpm as F
    I = pd.read_parquet(N / "ideb_longo.parquet"); e = F.exposicao(2); t = csv("ideb_fpm"); t = t[t.papel == "principal"].set_index("etapa")
    for et in ("iniciais", "finais"):
        d = F.janela(F.montar(I, "Municipal", et, e), [2015, 2017, 2019, 2021]); a = F.um(({}, d, "ideb", {})); b = F.um(({}, d.assign(ideb=d.ideb + .1 * d.t / np.log(1.1)), "ideb", {}))
        assert abs(a["efeito_10pct"] - t.efeito_10pct[et]) < 1e-6 and abs(a["ep"] - t.ep[et]) < 1e-6 and a["n"] == t.n[et] and abs(b["efeito_10pct"] - a["efeito_10pct"] - .1) < 1e-6


def test_C20_todas_as_especificacoes_publicadas_e_texto_proporcional():
    t = csv("ideb_fpm"); assert t.groupby(["etapa", "papel"]).size().to_dict() == {(e, p): n for e in ("iniciais", "finais") for p, n in (("principal", 1), ("secundário", 8), ("validade", 3))}
    assert (t.p_holm.dropna() > .05).all(); r = md("relatorios/fase6/relatorio_tecnico_fase6.md"); assert "não foi detectado, o que não prova que seja zero" in r and "não está liberado neste ambiente" not in r


def test_C19_regras_registradas_e_criterio_original_nao_apagado():
    reg = (DOC / "especificacoes_registro.txt").read_text()
    for f in ("especificacoes_antes_dos_resultados.md", "especificacoes_adendo_1.md"): assert hashlib.sha256((DOC / f).read_bytes()).hexdigest() in reg, f
    v = csv("rais_validade_permanentes"); m = csv("rais_validade_permanentes_municipios"); g = m[m.ate5mil_papel != "sem mudança"]; assert v.criterio_original_pct[1] < 80 <= v.validas_pct[1] and "depois da falha" in md("docs/auditoria/novos_dados/relatorio.md")
    assert abs(100 * g.razao.between(.67, 1.5).mean() - v.criterio_original_pct[1]) < 1e-9 and abs(100 * g.razao_perm.between(.67, 1.5).mean() - v.validas_pct[1]) < 1e-9


def test_C19_taxas_e_custos_coerentes_com_o_texto():
    s = csv("rais_saidas"); assert np.allclose(s.taxa_pct, 100 * s.saidas / (s.ativos + s.saidas)) and np.allclose(s.taxa_pct, s.a_pedido_pct + s.aposentadoria_pct + s.morte_pct) and 2 < s.taxa_pct[0] < 5
    c = csv("rais_salarios").set_index(["recorte", "regra"]).custo_mi
    for r in c.index.levels[0]: assert c[r, "Ao maior valor do grupo"] > c[r, "Ao valor da sede, sem reduzir ninguém"] > c[r, "Ao valor da sede (sobe e desce)"]
    r = md("relatorios/fase7/relatorio_tecnico_fase7.md"); assert "contas condicionais" in r and "não coletada nesta fase" not in r and "mede 3,9% de saídas" in r


def test_C19_deslocamento_e_celulas_pequenas():
    d = csv("deslocamento_municipios"); v = csv("deslocamento_resumo").set_index("medida").valor; o = d[d.minutos.notna()]; m = pd.read_parquet(config.PROCESSED / "fase7" / "fusao_municipios.parquet")
    assert set(d.cod_ibge) == set(m.cod_ibge[m.ate5mil_papel == "absorvido"]) and len(o) == v.com_caminho and o.minutos.median() == v.minutos_mediana and (o.tarifa_reais_2025 > 0).all()
    assert not list(N.glob("agregado*")) and not any({"cbo4", "idade"} & set(pd.read_csv(f, nrows=1).columns) for f in N.glob("*.csv"))      # somas por ocupação e idade não são publicadas


if __name__ == "__main__":
    e = 0; so = sys.argv[1:]
    for n, t in list(globals().items()):
        if n.startswith("test_") and (not so or n in so):
            try: t(); print("ok", n, flush=True)
            except Exception: e += 1; print("FALHOU", n, flush=True); traceback.print_exc()
    sys.exit(e > 0)
