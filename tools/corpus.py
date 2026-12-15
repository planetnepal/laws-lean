#!/usr/bin/env python3
"""Verify and rebuild the raw source corpus from the public source register.

The raw documents under data/corpus/np/raw/ are not in this repository (their reuse terms are
unresolved; see docs/decisions/2026-12-15-raw-corpus-hosting.md). The register in
data/versions/sources.d/*.toml lists every file with its URL, sha256 and local path, so anyone
can re-download it and prove they hold the same bytes.

  python3 tools/corpus.py verify                 check every registered file; exit 2 if any is missing or differs
  python3 tools/corpus.py fetch [--mirror URL]   download what is missing or differs from its recorded URL,
                                                 keep it only if the sha256 matches, then fill remaining gaps
                                                 from a private Git mirror (--mirror or LAWS_LEAN_CORPUS_MIRROR)

Downloaded bytes are data: they are written to their registered path and never executed.
`fetch` logs to ~/.local/state/laws-lean/logs/ (or $XDG_STATE_HOME) as well as stderr; its first
line names the log file and its last line is DONE or FAILED.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import os
import shutil
import subprocess
import sys
import time
import tomllib
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTER = ROOT / "data/versions/sources.d"
USER_AGENT = "Mozilla/5.0 (compatible; laws-lean-corpus/1.0)"
ATTEMPTS = 2            # per file, per run
READ_TIMEOUT = 60       # seconds without data before a download is abandoned
FILE_DEADLINE = 900     # seconds for one file, all attempts included
GIT_TIMEOUT = 900       # seconds for one git clone or fetch
PROGRESS_EVERY = 30     # seconds between progress lines while waiting

LOG_FILE: Path | None = None


def log(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}"
    print(line, file=sys.stderr, flush=True)
    if LOG_FILE:
        with LOG_FILE.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def log_init(name: str) -> None:
    global LOG_FILE
    base = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
    d = base / "laws-lean/logs"
    d.mkdir(parents=True, exist_ok=True)
    LOG_FILE = d / f"{name}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.log"
    LOG_FILE.touch()
    log(f"log: {LOG_FILE} ({name}, pid {os.getpid()})")


@dataclass(frozen=True)
class Source:
    register: str
    title: str
    url: str
    sha256: str
    size: int
    local_path: str

    def path(self, root: Path) -> Path:
        return root / self.local_path


def load(register: Path = REGISTER) -> list[Source]:
    out = []
    for f in sorted(register.glob("*.toml")):
        for s in tomllib.loads(f.read_text(encoding="utf-8")).get("source", []):
            # A capture (e.g. the Wayback Machine) is where the bytes came from when the
            # official URL has since died, so it is the URL to fetch.
            url = s.get("retrieved_from") or s["official_url"]
            out.append(Source(f.name, s["title"], url, s["sha256"], int(s["size_bytes"]), s["local_path"]))
    paths = [s.local_path for s in out]
    dupes = {p for p in paths if paths.count(p) > 1}
    if dupes:
        raise SystemExit(f"register lists these paths more than once: {sorted(dupes)}")
    return out


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def state(src: Source, root: Path) -> str:
    p = src.path(root)
    if not p.is_file():
        return "missing"
    return "ok" if digest(p) == src.sha256 else "differs"


def verify(sources: list[Source], root: Path) -> dict[str, list[Source]]:
    out: dict[str, list[Source]] = {"ok": [], "missing": [], "differs": []}
    for s in sources:
        out[state(s, root)].append(s)
    return out


def _download(url: str, dest: Path, deadline: float) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=READ_TIMEOUT) as resp:
        gz = (resp.headers.get("Content-Encoding") or "").lower() == "gzip"
        last, got = time.monotonic(), 0
        with dest.open("wb") as out:
            while chunk := resp.read(1 << 16):
                out.write(chunk)
                got += len(chunk)
                now = time.monotonic()
                if now > deadline:
                    raise TimeoutError(f"deadline of {FILE_DEADLINE}s passed")
                if now - last >= PROGRESS_EVERY:
                    log(f"  waiting on {url}: {got} bytes so far")
                    last = now
    if gz:  # the register records the decoded document, as served to a browser
        data = gzip.decompress(dest.read_bytes())
        dest.write_bytes(data)


def fetch_one(src: Source, root: Path) -> bool:
    dest = src.path(root)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    deadline = time.monotonic() + FILE_DEADLINE
    for attempt in range(1, ATTEMPTS + 1):
        t0 = time.monotonic()
        log(f"start download {src.local_path} attempt {attempt}/{ATTEMPTS}")
        try:
            _download(src.url, tmp, deadline)
        except Exception as exc:  # network, HTTP, timeout, decode
            log(f"end download {src.local_path}: failed ({type(exc).__name__}: {exc}) "
                f"after {time.monotonic() - t0:.1f}s")
            tmp.unlink(missing_ok=True)
            if time.monotonic() > deadline:
                break
            continue
        got = digest(tmp)
        if got == src.sha256:
            tmp.replace(dest)
            log(f"end download {src.local_path}: ok, sha256 matches, {time.monotonic() - t0:.1f}s")
            return True
        log(f"end download {src.local_path}: sha256 {got[:12]}… does not match the register "
            f"({src.sha256[:12]}…); the source has changed or moved. Not kept.")
        tmp.unlink(missing_ok=True)
        return False  # a different file will not become the right one on retry
    return False


def _git(args: list[str], cwd: Path | None = None) -> None:
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_SSH_COMMAND=os.environ.get(
        "GIT_SSH_COMMAND", "ssh -o BatchMode=yes -o ConnectTimeout=20"))
    t0 = time.monotonic()
    log(f"start git {' '.join(args)}")
    proc = subprocess.Popen(["git", *args], cwd=cwd, env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    deadline = t0 + GIT_TIMEOUT
    while True:
        try:
            out, _ = proc.communicate(timeout=PROGRESS_EVERY)
            break
        except subprocess.TimeoutExpired:
            if time.monotonic() > deadline:
                proc.kill()
                proc.communicate()
                log(f"end git {args[0]}: timed out after {GIT_TIMEOUT}s")
                raise RuntimeError("git timed out")
            log(f"  waiting on git {args[0]} ({time.monotonic() - t0:.0f}s)")
    for line in (out or "").splitlines():
        log(f"  git: {line}")
    log(f"end git {args[0]}: exit {proc.returncode}, {time.monotonic() - t0:.1f}s")
    if proc.returncode:
        raise RuntimeError(f"git {args[0]} exited {proc.returncode}")


def from_mirror(mirror: str, need: list[Source], root: Path, cache: Path) -> list[Source]:
    """Copy each needed file from a private Git mirror, keeping it only if its sha256 matches."""
    if (cache / ".git").is_dir():
        _git(["fetch", "--prune", "origin"], cwd=cache)
        _git(["reset", "--hard", "origin/HEAD"], cwd=cache)
    else:
        cache.parent.mkdir(parents=True, exist_ok=True)
        _git(["clone", "--quiet", mirror, str(cache)])
    raw = root / "data/corpus/np/raw"
    still = []
    for s in need:
        rel = s.path(root).relative_to(raw)
        cand = cache / rel
        if cand.is_file() and digest(cand) == s.sha256:
            s.path(root).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(cand, s.path(root))
            log(f"mirror: {s.local_path} restored, sha256 matches")
        else:
            log(f"mirror: {s.local_path} {'absent' if not cand.is_file() else 'differs'} in the mirror")
            still.append(s)
    return still


def cmd_verify(root: Path) -> int:
    v = verify(load(root / "data/versions/sources.d"), root)
    for kind in ("missing", "differs"):
        for s in v[kind]:
            print(f"{kind:8} {s.local_path}")
    print(f"{len(v['ok'])} ok, {len(v['missing'])} missing, {len(v['differs'])} differ")
    return 0 if not (v["missing"] or v["differs"]) else 2


def cmd_fetch(root: Path, mirror: str | None, cache: Path) -> int:
    log_init("corpus-fetch")
    try:
        sources = load(root / "data/versions/sources.d")
        v = verify(sources, root)
        need = v["missing"] + v["differs"]
        log(f"register: {len(sources)} files; {len(v['ok'])} ok, {len(v['missing'])} missing, "
            f"{len(v['differs'])} differ")
        failed = [s for s in need if not fetch_one(s, root)]
        if failed and mirror:
            log(f"{len(failed)} files not recoverable from their URLs; trying the private mirror")
            failed = from_mirror(mirror, failed, root, cache)
        elif failed:
            log(f"{len(failed)} files not recoverable from their URLs and no mirror is configured "
                "(--mirror or LAWS_LEAN_CORPUS_MIRROR)")
        for s in failed:
            log(f"unrecovered: {s.local_path} ({s.url})")
        log(f"state: {len(sources) - len(failed)}/{len(sources)} files present with matching sha256")
        log("DONE" if not failed else f"FAILED: {len(failed)} files unrecovered")
        return 0 if not failed else 2
    except Exception as exc:
        log(f"FAILED: {type(exc).__name__}: {exc}")
        return 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("verify")
    f = sub.add_parser("fetch")
    f.add_argument("--mirror", default=os.environ.get("LAWS_LEAN_CORPUS_MIRROR"),
                   help="Git URL of a private mirror of data/corpus/np/raw")
    f.add_argument("--cache", type=Path,
                   default=Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "laws-lean/corpus-mirror")
    a = ap.parse_args(argv)
    if a.cmd == "verify":
        return cmd_verify(a.root)
    return cmd_fetch(a.root, a.mirror, a.cache)


if __name__ == "__main__":
    sys.exit(main())
