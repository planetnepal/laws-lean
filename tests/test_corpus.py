"""tools/corpus.py: verify the register, fetch by hash, fall back to a private Git mirror."""

import gzip
import hashlib
import http.server
import importlib.util
import subprocess
import sys
import threading
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("corpus", Path(__file__).parents[1] / "tools/corpus.py")
corpus = importlib.util.module_from_spec(spec)
sys.modules["corpus"] = corpus      # dataclasses look the module up there (required on Python 3.14)
spec.loader.exec_module(corpus)


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    root = tmp_path / "repo"
    (root / "data/versions/sources.d").mkdir(parents=True)
    web = tmp_path / "web"
    web.mkdir()
    return root, web


def register(root: Path, entries: list[dict]) -> None:
    lines = []
    for e in entries:
        lines.append("[[source]]")
        for k, v in e.items():
            lines.append(f'{k} = {v!r}' if isinstance(v, int) else f'{k} = "{v}"')
    (root / "data/versions/sources.d/t.toml").write_text("\n".join(lines) + "\n")


def entry(name: str, body: bytes, url: str, **extra) -> dict:
    return {"title": name, "official_url": url, "sha256": sha(body), "size_bytes": len(body),
            "local_path": f"data/corpus/np/raw/doc/{name}", **extra}


def test_verify_reports_missing_and_different(repo):
    root, web = repo
    register(root, [entry("a.pdf", b"A", "file:///nowhere"), entry("b.pdf", b"B", "file:///nowhere")])
    raw = root / "data/corpus/np/raw/doc"
    raw.mkdir(parents=True)
    (raw / "b.pdf").write_bytes(b"tampered")
    v = corpus.verify(corpus.load(root / "data/versions/sources.d"), root)
    assert [s.local_path.rsplit("/", 1)[1] for s in v["missing"]] == ["a.pdf"]
    assert [s.local_path.rsplit("/", 1)[1] for s in v["differs"]] == ["b.pdf"]
    assert corpus.cmd_verify(root) == 2


def test_fetch_keeps_only_matching_bytes(repo):
    root, web = repo
    (web / "good.pdf").write_bytes(b"GOOD")
    (web / "moved.pdf").write_bytes(b"NEW EDITION")
    register(root, [entry("good.pdf", b"GOOD", (web / "good.pdf").as_uri()),
                    entry("moved.pdf", b"OLD EDITION", (web / "moved.pdf").as_uri())])
    assert corpus.cmd_fetch(root, mirror=None, cache=root / "cache") == 2
    raw = root / "data/corpus/np/raw/doc"
    assert (raw / "good.pdf").read_bytes() == b"GOOD"
    assert not (raw / "moved.pdf").exists()          # a changed source is never kept
    assert not list(raw.glob("*.part"))
    log = next((root.parent / "state/laws-lean/logs").glob("corpus-fetch-*.log")).read_text()
    assert log.splitlines()[0].split(" ", 1)[1].startswith("log: ")
    assert log.splitlines()[-1].endswith("FAILED: 1 files unrecovered")


def test_capture_url_wins_and_gzip_is_decoded(repo):
    root, _ = repo

    class Gz(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            body = gzip.compress(b"DOC")
            self.send_response(200)
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), Gz)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        capture = f"http://127.0.0.1:{srv.server_port}/capture.pdf"
        register(root, [entry("doc.pdf", b"DOC", "file:///dead/official.pdf", retrieved_from=capture)])
        assert corpus.load(root / "data/versions/sources.d")[0].url == capture
        assert corpus.cmd_fetch(root, mirror=None, cache=root / "cache") == 0
        assert (root / "data/corpus/np/raw/doc/doc.pdf").read_bytes() == b"DOC"
    finally:
        srv.shutdown()


def test_mirror_fills_what_urls_cannot(repo, tmp_path):
    root, web = repo
    register(root, [entry("gone.pdf", b"ARCHIVED", "file:///dead/gone.pdf")])
    mirror = tmp_path / "mirror"
    (mirror / "doc").mkdir(parents=True)
    (mirror / "doc/gone.pdf").write_bytes(b"ARCHIVED")
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "init.defaultBranch=main"]
    subprocess.run([*git, "init", "-q"], cwd=mirror, check=True)
    subprocess.run([*git, "add", "."], cwd=mirror, check=True)
    subprocess.run([*git, "commit", "-qm", "corpus"], cwd=mirror, check=True)
    assert corpus.cmd_fetch(root, mirror=str(mirror), cache=tmp_path / "cache") == 0
    assert (root / "data/corpus/np/raw/doc/gone.pdf").read_bytes() == b"ARCHIVED"
    # A second run reuses the cached clone and has nothing to do.
    assert corpus.cmd_fetch(root, mirror=str(mirror), cache=tmp_path / "cache") == 0


def test_real_register_is_consistent():
    sources = corpus.load()
    assert len(sources) == len({s.local_path for s in sources})
    for s in sources:
        assert s.local_path.startswith("data/corpus/np/raw/")
        assert len(s.sha256) == 64 and s.size > 0
