"""Refaz manifest/repositorio_sha256.txt com o SHA-256 de cada arquivo versionado. Rodar depois da ÚLTIMA alteração e antes do commit final.

Uso:  python3 -I code/gerar_manifesto.py            grava
      python3 -I code/gerar_manifesto.py --conferir  só compara e sai com erro se algo divergir"""
import hashlib, json, subprocess, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]; M = R / "manifest" / "repositorio_sha256.txt"
if "--conferir" not in sys.argv:                                   # refaz também os hashes das saídas de cada fase, sem mudar a lista de arquivos
    for m in sorted((R / "manifest").glob("*_saidas.jsonl")):
        L = [json.loads(l) for l in m.read_text(encoding="utf-8").splitlines()]; m.write_text("".join(json.dumps({"arquivo": x["arquivo"], "bytes": (R / x["arquivo"]).stat().st_size, "sha256": hashlib.sha256((R / x["arquivo"]).read_bytes()).hexdigest()}, ensure_ascii=False) + "\n" for x in L if (R / x["arquivo"]).is_file()), encoding="utf-8")
arq = sorted(a for a in subprocess.run(["git", "ls-files", "-z"], cwd=R, capture_output=True, text=True, check=True).stdout.split("\0") if a and a != str(M.relative_to(R)))
novo = {a: hashlib.sha256((R / a).read_bytes()).hexdigest() for a in arq if (R / a).is_file()}
if "--conferir" in sys.argv:
    v = dict(reversed(l.split("  ", 1)) for l in M.read_text(encoding="utf-8").splitlines()); d = [a for a in v if novo.get(a) != v[a]]; f = [a for a in novo if a not in v]
    print(f"{len(v)} no manifesto; {len(d)} divergentes ou ausentes; {len(f)} fora do manifesto", *d[:20], *f[:20], sep="\n"); sys.exit(bool(d or f))
M.write_text("".join(f"{h}  {a}\n" for a, h in novo.items()), encoding="utf-8"); print("ok:", len(novo), "arquivos")
