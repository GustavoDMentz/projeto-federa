"""Baixa a exportação oficial do IPS Brasil 2026 e devolve às tabelas da Fase I os indicadores que não vêm no repositório.

Uso:  python3 -I code/completar_ips.py

O site do IPS Brasil marca os dados como "Todos os direitos reservados", por isso o repositório não traz a exportação original
nem os 57 indicadores por município. Este passo baixa o arquivo do próprio site, confere o hash com o do manifesto e refaz:
  raw/ips/ips_brasil_2026_export.csv, interim/ips_2026.* e as colunas `ips26__` de processed/base_municipal_consolidada.*
É preciso rodá-lo antes de refazer as Fases III e V e antes de code/tests/test_fase5.py. Pode ser repetido sem problema."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
import run_phase1 as F1
from federa import config, sources
from federa.fetch import sha256


def main():
    esperado = [json.loads(l) for l in open(config.MANIFEST / "manifest.jsonl", encoding="utf-8")]
    esperado = next(r["sha256"] for r in esperado if r.get("fonte") == "ips_brasil_2026")          # a primeira linha é a do estudo
    mun = pd.read_parquet(config.INTERIM / "municipios_ibge.parquet"); ips, aud = sources.ips_2026(mun)
    igual = sha256(config.RAW / "ips" / "ips_brasil_2026_export.csv") == esperado
    F1.salvar(ips, "ips_2026", config.INTERIM); F1.salvar(aud, "ips_2026_auditoria_ligacao", config.INTERIM)
    b = pd.read_parquet(config.PROCESSED / "base_municipal_consolidada.parquet"); p = next(i for i, c in enumerate(b.columns) if c.startswith("ips26__"))
    x = ips.drop(columns=["Município", "UF"]); x = x.rename(columns={c: "ips26__" + c for c in x.columns if c != "cod_ibge"})
    antes, depois = [c for c in b.columns[:p]], [c for c in b.columns[p:] if not c.startswith("ips26__")]
    F1.salvar(b[antes].merge(x, on="cod_ibge", how="left").merge(b[["cod_ibge"] + depois], on="cod_ibge", how="left"), "base_municipal_consolidada", config.PROCESSED)
    print("ok: indicadores do IPS 2026 devolvidos à base.")
    if not igual: print("ATENÇÃO: o arquivo do site mudou desde o estudo (hash diferente do manifesto). Os resultados podem não se repetir exatamente.")


if __name__ == "__main__": main()
