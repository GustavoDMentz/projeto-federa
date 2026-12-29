"""Fase I do Projeto Federa: constrói a base municipal nacional.

Uso:  python3 -I run_phase1.py [--etapas ibge,ipca,sidra,siconfi,tesouro,ips,consolidar]
                               [--limite-entes N]   (teste com N municípios)

Cada etapa grava o bruto em raw/, intermediários em interim/ e registra
fontes no manifesto (manifest/manifest.jsonl). Fonte indisponível vira
registro em manifest/bloqueios.jsonl e a etapa é pulada; nada é inventado.
"""
from __future__ import annotations
import argparse, json, sys, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
from federa import config, sources, transform
from federa.fetch import SourceUnavailable, record_blocker

ETAPAS = ["ibge", "ipca", "sidra", "siconfi", "tesouro", "ips", "consolidar"]


def salvar(df: pd.DataFrame, nome: str, pasta: Path, csv: bool = True) -> None:
    pasta.mkdir(parents=True, exist_ok=True)
    df.to_parquet(pasta / f"{nome}.parquet", index=False)
    if not csv:
        return
    # A pasta do projeto limita o tamanho de cada arquivo: tabelas grandes vão em CSV comprimido.
    if len(df) > 500_000:
        df.to_csv(pasta / f"{nome}.csv.gz", index=False, compression="gzip")
    else:
        df.to_csv(pasta / f"{nome}.csv", index=False)


def etapa_ibge(ctx):
    mun = sources.municipios_ibge()
    salvar(mun, "municipios_ibge", config.INTERIM)
    ctx["municipios"] = mun


def etapa_ipca(ctx):
    ipca = sources.ipca_mensal()
    fat = transform.ipca_fatores(ipca, config.ANO_BASE_PRECOS)
    salvar(fat, "ipca_fatores_anuais", config.INTERIM)
    ctx["ipca"] = fat


def etapa_sidra(ctx):
    falhas = []
    for nome in config.SIDRA_TABELAS:
        try:
            salvar(sources.sidra(nome), f"sidra_{nome}", config.INTERIM)
        except (SourceUnavailable, ValueError) as e:
            falhas.append(nome)
            if isinstance(e, ValueError):
                record_blocker(f"sidra_{nome}", "", str(e))
    if falhas:
        raise SourceUnavailable(f"tabelas SIDRA sem dados: {', '.join(falhas)}")


def ler_pacote_dca(path):
    """Lê raw/siconfi/dca/<ano>_<anexo>.jsonl.gz (gerado por federa/siconfi_crawl.py)."""
    import gzip, json
    linhas, vazios = [], []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for ln in f:
            d = json.loads(ln)
            if not d["items"]:
                vazios.append(d["cod_ibge_consultado"])
            # Anexo I-E lista primeiro o bloco "Despesas Exceto Intraorçamentárias" e depois
            # "Despesas Intraorçamentárias"; a ordem dos itens marca o bloco de cada linha.
            seg = {}
            for it in d["items"]:
                col = it.get("coluna")
                conta = str(it.get("conta", ""))
                if conta.startswith("Despesas Exceto Intra"):
                    seg[col] = "exceto"
                elif conta.startswith("Despesas Intra"):
                    seg[col] = "intra"
                    it = {**it, "segmento": "intra_total"}
                    linhas.append(it)
                    continue
                linhas.append({**it, "segmento": seg.get(col, "")})
    df = pd.DataFrame(linhas)
    if not df.empty:
        df["cod_ibge"] = df["cod_ibge"].astype(str).str.zfill(7)
        df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    return df, vazios


def etapa_siconfi(ctx, limite=None):
    """Lê os pacotes da DCA já coletados e classifica as contas (ver federa/regras_dca.csv)."""
    regras = pd.read_csv(Path(__file__).parent / "federa" / "regras_dca.csv")
    d = config.RAW / "siconfi" / "dca"
    cobertura = []
    for ano in ctx.get("anos") or config.ANOS_FISCAIS:
        blocos = []
        for anexo_key in config.DCA_ANEXOS:
            p = d / f"{ano}_{anexo_key}.jsonl.gz"
            if not p.exists():
                cobertura.append({"exercicio": ano, "anexo": anexo_key, "pacote": False})
                continue
            df, vazios = ler_pacote_dca(p)
            cobertura.append({"exercicio": ano, "anexo": anexo_key, "pacote": True,
                              "entes_com_dados": df["cod_ibge"].nunique() if not df.empty else 0,
                              "entes_sem_dca": len(vazios), "linhas": len(df)})
            pd.DataFrame({"cod_ibge": vazios}).to_csv(config.INTERIM / f"siconfi_dca_{ano}_{anexo_key}_sem_dados.csv", index=False)
            if not df.empty:
                blocos.append(df.assign(anexo_key=anexo_key))
        if not blocos:
            continue
        dca = pd.concat(blocos, ignore_index=True)
        salvar(dca, f"siconfi_dca_{ano}_long", config.INTERIM, csv=False)  # bruto já está em raw/
        val, aud = transform.classificar_contas(dca, regras)
        salvar(val, f"siconfi_dca_{ano}_variaveis", config.INTERIM)
        salvar(aud, f"siconfi_dca_{ano}_auditoria_contas", config.INTERIM)
    cob = pd.DataFrame(cobertura)
    antigo = config.INTERIM / "siconfi_dca_cobertura.parquet"
    if ctx.get("anos") and antigo.exists():  # rodada parcial: preserva os outros anos
        prev = pd.read_parquet(antigo)
        cob = pd.concat([prev[~prev["exercicio"].isin(ctx["anos"])], cob]).sort_values(["exercicio", "anexo"])
    salvar(cob, "siconfi_dca_cobertura", config.INTERIM)


def etapa_tesouro(ctx):
    for chave in config.TESOURO_PACOTES:
        sources.tesouro_pacote(chave, anos=config.ANOS_FISCAIS)
    mun = pd.read_parquet(config.INTERIM / "municipios_ibge.parquet")
    t, cob, aud = sources.tesouro_transferencias_ler(mun)
    salvar(t, "tesouro_transferencias_mensais", config.INTERIM)
    salvar(cob, "tesouro_transferencias_cobertura_meses", config.INTERIM)
    salvar(aud, "tesouro_transferencias_auditoria_ligacao", config.INTERIM)


def etapa_ips(ctx):
    mun = pd.read_parquet(config.INTERIM / "municipios_ibge.parquet")
    ips, audit = sources.ips_2026(mun)
    salvar(ips, "ips_2026", config.INTERIM)
    salvar(audit, "ips_2026_auditoria_ligacao", config.INTERIM)


def etapa_consolidar(ctx):
    from federa import build
    mun = pd.read_parquet(config.INTERIM / "municipios_ibge.parquet")
    fat = pd.read_parquet(config.INTERIM / "ipca_fatores_anuais.parquet")
    # ---- painel anual
    painel = build.populacao_anual().merge(build.pib_anual(), on=["cod_ibge", "ano"], how="outer")
    if (config.INTERIM / "tesouro_transferencias_mensais.parquet").exists():
        painel = painel.merge(build.fpm_tesouro_anual(), on=["cod_ibge", "ano"], how="outer")
    anuais = sorted(config.INTERIM.glob("siconfi_dca_*_variaveis.parquet"))
    if anuais:
        fiscal = pd.concat([pd.read_parquet(p) for p in anuais], ignore_index=True).rename(columns={"exercicio": "ano"})
        fiscal["ano"] = fiscal["ano"].astype(int)
        fiscal["cod_ibge"] = fiscal["cod_ibge"].astype(str).str.zfill(7)
        if {"fpm_bruto", "fpm_deducao_fundeb"} <= set(fiscal.columns):
            ded = fiscal[["fpm_deducao_fundeb"] + [c for c in ["fpm_outras_deducoes"] if c in fiscal]].sum(axis=1, min_count=1)
            fiscal["fpm_liquido"] = fiscal["fpm_bruto"] - ded.abs()
        painel = painel.merge(fiscal, on=["cod_ibge", "ano"], how="outer")
    painel = painel[painel["ano"].isin(config.ANOS_FISCAIS)]
    monet = [c for c in painel.columns if c.startswith(("pib", "vab_", "impostos_liq", "fpm_", "fundeb_", "rec_", "desp_"))
             and painel[c].dtype.kind == "f"]
    painel = transform.deflacionar(painel, monet, fat, col_ano="ano")
    for c in monet:
        painel[c + "_real_pc"] = painel[c + "_real"] / painel["populacao"]
    painel = painel.drop(columns=["fator_para_base"], errors="ignore").sort_values(["cod_ibge", "ano"])
    salvar(painel, "painel_municipal_anual", config.PROCESSED)
    # ---- base transversal
    reais = [c for c in painel.columns if c.endswith("_real_pc")]
    med = transform.medias_plurianuais(painel, "cod_ibge", "ano", reais, config.JANELAS_MEDIAS)
    med = med.loc[:, (med.notna().any()) | (med.columns == "cod_ibge")]
    base = mun.merge(build.censo2022(), on="cod_ibge", how="left")
    ips_p = config.INTERIM / "ips_2026.parquet"
    if ips_p.exists():
        ips = pd.read_parquet(ips_p).drop(columns=["Município", "UF"])
        ips = ips.rename(columns={c: "ips26__" + c for c in ips.columns if c not in ("cod_ibge",)})
        base = base.merge(ips, on="cod_ibge", how="left")
    base = base.merge(med, on="cod_ibge", how="left")
    salvar(base, "base_municipal_consolidada", config.PROCESSED)
    cob = pd.concat([transform.cobertura(base.drop(columns=["municipio", "uf", "cod_uf", "regiao"]), total=len(mun))
                     .assign(tabela="base_municipal_consolidada"),
                     painel.drop(columns=["cod_ibge"]).set_index("ano").notna().groupby(level=0).sum()
                     .T.rename(columns=str).rename_axis("variavel").reset_index()
                     .assign(tabela="painel (municípios com dado por ano)")],
                    ignore_index=True)
    salvar(cob, "cobertura_variaveis", config.PROCESSED)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--etapas", default=",".join(ETAPAS))
    ap.add_argument("--anos", default=None, help="ex.: 2019-2021 (só etapa siconfi)")
    a = ap.parse_args(argv)
    ctx, status = {}, {}
    if a.anos:
        i, j = (int(x) for x in a.anos.split("-")) if "-" in a.anos else (int(a.anos),) * 2
        ctx["anos"] = list(range(i, j + 1))
    for e in a.etapas.split(","):
        fn = globals()[f"etapa_{e}"]
        try:
            fn(ctx)
            status[e] = "ok"
        except (SourceUnavailable, FileNotFoundError, ValueError) as ex:
            status[e] = f"bloqueada: {ex}"
        except Exception:
            status[e] = "erro: " + traceback.format_exc(limit=3)
    config.MANIFEST.mkdir(parents=True, exist_ok=True)
    (config.MANIFEST / "ultima_execucao.json").write_text(json.dumps(status, ensure_ascii=False, indent=2))
    print(json.dumps(status, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
