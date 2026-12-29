"""Download com manifesto (SHA-256, data de acesso) e registro de bloqueios.

Nunca substitui uma fonte indisponível por valores inventados: em caso de
falha registra o bloqueio e levanta SourceUnavailable.
"""
from __future__ import annotations
import hashlib, json, time, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path
from . import config

MANIFEST_FILE = config.MANIFEST / "manifest.jsonl"
BLOCKERS_FILE = config.MANIFEST / "bloqueios.jsonl"


class SourceUnavailable(RuntimeError):
    pass


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _append(path: Path, rec: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def record_blocker(source_id: str, url: str, erro: str, **extra) -> None:
    _append(BLOCKERS_FILE, {"fonte": source_id, "url": url, "erro": erro, "data": _now(), **extra})


def fetch(url: str, dest: Path, source_id: str, *, retries: int = 3, timeout: int = 120,
          reuse: bool = True, meta: dict | None = None) -> Path:
    """Baixa `url` para `dest` e registra no manifesto. Reaproveita arquivo já baixado."""
    dest = Path(dest)
    if reuse and dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    last = None
    for tentativa in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": config.USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as r, open(dest.with_suffix(dest.suffix + ".part"), "wb") as f:
                status = r.status
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            dest.with_suffix(dest.suffix + ".part").rename(dest)
            _append(MANIFEST_FILE, {
                "fonte": source_id, "url": url, "arquivo": str(dest.relative_to(config.ROOT)),
                "bytes": dest.stat().st_size, "sha256": sha256(dest), "http_status": status,
                "acesso_utc": _now(), **(meta or {}),
            })
            return dest
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = e
            # 403 do proxy/servidor é decisão de política: não insistir.
            if (isinstance(e, urllib.error.HTTPError) and e.code in (401, 403, 404, 407)) \
                    or "403 Forbidden" in str(e) or "407" in str(e):
                break
            time.sleep(2 * tentativa)
    record_blocker(source_id, url, repr(last))
    raise SourceUnavailable(f"{source_id}: {url}: {last!r}")


def fetch_json(url: str, dest: Path, source_id: str, **kw):
    p = fetch(url, dest, source_id, **kw)
    with open(p, encoding="utf-8") as f:
        return json.load(f)
