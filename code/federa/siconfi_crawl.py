"""Coleta em massa da DCA (SICONFI) pela API oficial do Tesouro.

A consulta FINBRA em lote exige hCaptcha, então a coleta usa a API
(apidatalake.tesouro.gov.br), que pede uma requisição por município, ano e anexo.
Respostas ficam num cache local (rápido, retomável); ao fim de cada ano/anexo
tudo é empacotado em raw/siconfi/dca/<ano>_<anexo>.jsonl.gz, com hash no manifesto.

Uso: python3 -I siconfi_crawl.py --anos 2019-2025 [--workers 4] [--cache /tmp/siconfi_cache]
"""
from __future__ import annotations
import argparse, gzip, json, sys, threading, time, urllib.parse, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from federa import config
from federa.fetch import sha256, _append, _now, MANIFEST_FILE

_lock = threading.Lock()


def _get(url: str, tentativas: int = 6):
    espera = 2
    for t in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": config.USER_AGENT})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                raise
            time.sleep(espera); espera = min(espera * 2, 60)
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
            time.sleep(espera); espera = min(espera * 2, 60)
    raise RuntimeError(f"falhou após {tentativas} tentativas: {url}")


def baixar_ente(ano: int, anexo_key: str, cod: str, cache: Path) -> tuple[str, int | str]:
    dest = cache / str(ano) / anexo_key / f"{cod}.json"
    if dest.exists():
        return cod, "cache"
    anexo = config.DCA_ANEXOS[anexo_key]
    itens, offset = [], 0
    while True:
        q = urllib.parse.urlencode({"an_exercicio": ano, "no_anexo": anexo, "id_ente": cod, "offset": offset})
        d = _get(f"{config.SICONFI_API}/dca?{q}")
        itens.extend(d.get("items", []))
        if not d.get("hasMore"):
            break
        offset += len(d.get("items", []))
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part")
    tmp.write_text(json.dumps({"acesso_utc": _now(), "items": itens}, ensure_ascii=False))
    tmp.rename(dest)
    return cod, len(itens)


def empacotar(ano: int, anexo_key: str, codigos: list[str], cache: Path) -> Path:
    out = config.RAW / "siconfi" / "dca" / f"{ano}_{anexo_key}.jsonl.gz"
    out.parent.mkdir(parents=True, exist_ok=True)
    n_entes = n_itens = vazios = 0
    with gzip.open(out, "wt", encoding="utf-8") as f:
        for cod in codigos:
            p = cache / str(ano) / anexo_key / f"{cod}.json"
            if not p.exists():
                continue
            d = json.loads(p.read_text())
            n_entes += 1
            if not d["items"]:
                vazios += 1
            f.write(json.dumps({"cod_ibge_consultado": cod, "acesso_utc": d["acesso_utc"],
                                "items": d["items"]}, ensure_ascii=False) + "\n")
            n_itens += len(d["items"])
    _append(MANIFEST_FILE, {
        "fonte": "siconfi_dca", "url": f"{config.SICONFI_API}/dca?an_exercicio={ano}&no_anexo={config.DCA_ANEXOS[anexo_key]}&id_ente=<cod_ibge>",
        "arquivo": str(out.relative_to(config.ROOT)), "bytes": out.stat().st_size, "sha256": sha256(out),
        "acesso_utc": _now(), "exercicio": ano, "anexo": config.DCA_ANEXOS[anexo_key],
        "entes_consultados": n_entes, "entes_sem_itens": vazios, "itens": n_itens})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--anos", default="2019-2025")
    ap.add_argument("--anexos", default=",".join(config.DCA_ANEXOS))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--cache", default="/tmp/siconfi_cache")
    ap.add_argument("--limite", type=int, default=None)
    ap.add_argument("--pular-prontos", action="store_true", help="não refaz ano/anexo que já tem pacote em raw/")
    a = ap.parse_args(argv)
    i, j = (int(x) for x in a.anos.split("-")) if "-" in a.anos else (int(a.anos),) * 2
    mun = pd.read_parquet(config.INTERIM / "municipios_ibge.parquet")
    codigos = mun["cod_ibge"].tolist()[: a.limite]
    cache = Path(a.cache)
    for ano in range(i, j + 1):
        for anexo_key in a.anexos.split(","):
            if a.pular_prontos and (config.RAW / "siconfi" / "dca" / f"{ano}_{anexo_key}.jsonl.gz").exists():
                print(f"PRONTO {ano} {anexo_key}", flush=True); continue
            falhas, t0 = [], time.time()
            with ThreadPoolExecutor(a.workers) as ex:
                futs = {ex.submit(baixar_ente, ano, anexo_key, c, cache): c for c in codigos}
                for k, fu in enumerate(as_completed(futs), 1):
                    try:
                        fu.result()
                    except Exception as e:
                        falhas.append({"exercicio": ano, "anexo": anexo_key, "cod_ibge": futs[fu], "erro": repr(e)})
                    if k % 500 == 0:
                        print(f"{ano} {anexo_key}: {k}/{len(codigos)} ({time.time()-t0:.0f}s)", flush=True)
            if falhas:
                for fl in falhas:
                    _append(config.MANIFEST / "siconfi_falhas.jsonl", {**fl, "data": _now()})
            if not falhas:
                empacotar(ano, anexo_key, codigos, cache)
            print(f"FEITO {ano} {anexo_key}: falhas={len(falhas)} tempo={time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
