"""Check every arm's frozen files against its FROZEN checksums.

    python3 verify_frozen.py            # verify
    python3 verify_frozen.py --published  # check the published files against published-checksums.txt
    python3 verify_frozen.py --redact   # (once, before publishing) replace machine paths in place

The arms ran on one machine and wrote its paths into logs, replay commands and a few defaults. Before
the repository was published those paths were replaced by two placeholders, `<repo>` for the checkout
and `<home>` for the home folder. Neither placeholder occurred in any file before, so the replacement
is exactly reversible: this script puts the original paths back in memory and compares each frozen
file with the sha256 its arm recorded at the freeze. That needs the original paths, which are not
published: on the machine that ran the arms they are the checkout and the home folder, and elsewhere
they can be passed with --repo and --home.

`published-checksums.txt` was written at the same time, after the originals had been checked against
FROZEN. It holds the sha256 of each frozen file as published, so anyone can check with
`--published` that nothing has changed since.

To run an arm's code from a fresh checkout, replace `<repo>` with the checkout's path in the arm's
files, or pass the packet paths the code accepts on its command line.

Expected differences, reported but not failures:
- EFFORT.md, which each arm kept writing after its freeze, as its FROZEN file says;
- files that are not published: build caches (.lake/, _build/, _targets/) and executables.
"""
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = ["lean", "z3", "z3-c2", "clingo", "catala"]
ROOT = HERE.parents[1]
REPO = str(ROOT)        # the original paths are this checkout and its home folder on the machine
HOME = str(Path.home())  # that ran the arms; elsewhere, pass --repo PATH --home PATH to restore them
for flag in ("--repo", "--home"):
    if flag in sys.argv:
        globals()[flag[2:].upper()] = sys.argv[sys.argv.index(flag) + 1]
PUBLISHED = HERE / "published-checksums.txt"
LINE = re.compile(r"^([0-9a-f]{64})\s+\*?(\S.*?)\s*$")


def restore(data: bytes) -> bytes:
    return data.replace(b"<repo>", REPO.encode()).replace(b"<home>", HOME.encode())


def redact(data: bytes) -> bytes:
    return data.replace(REPO.encode(), b"<repo>").replace(HOME.encode(), b"<home>")


def frozen_files():
    for arm in ARMS:
        yield from sorted((HERE / arm).glob("FROZEN"))
        yield from sorted((HERE / arm).glob("amend-fy2083-84/FROZEN"))


def verify_published():
    bad = 0
    lines = PUBLISHED.read_text(encoding="utf-8").splitlines()
    for line in lines:
        want, rel = LINE.match(line).groups()
        if hashlib.sha256((HERE / rel).read_bytes()).hexdigest() != want:
            bad += 1
            print(f"CHANGED {rel}")
    print(f"{len(lines) - bad} of {len(lines)} published frozen files unchanged")
    return bad == 0


def write_published():
    rows = []
    for fz in frozen_files():
        for line in fz.read_text(encoding="utf-8").splitlines():
            m = LINE.match(line)
            p = m and (fz.parent / m.group(2)).resolve()
            if p and p.exists() and p.name != "EFFORT.md":
                rows.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(HERE)}")
    PUBLISHED.write_text("\n".join(sorted(set(rows), key=lambda r: r[66:])) + "\n", encoding="utf-8")
    print(f"wrote {PUBLISHED.name} ({len(rows)} files)")


def verify():
    ok = after = unpublished = bad = 0
    for fz in frozen_files():
        base = fz.parent
        for line in fz.read_text(encoding="utf-8").splitlines():
            m = LINE.match(line)
            if not m:
                continue
            want, rel = m.groups()
            p = (base / rel).resolve()
            name = f"{p.relative_to(HERE)}"
            if not p.exists():
                unpublished += 1
                continue
            got = hashlib.sha256(restore(p.read_bytes())).hexdigest()
            if got == want:
                ok += 1
            elif p.name == "EFFORT.md":
                after += 1
            else:
                bad += 1
                print(f"CHANGED {name}")
    print(f"{ok} frozen files match; {after} effort logs changed after the freeze, as expected; "
          f"{unpublished} listed files not present (build caches, executables); {bad} changed")
    return bad == 0


def redact_tree(paths):
    """Replace machine paths in every file. All files are checked before any is changed: a file that
    already holds a placeholder and still holds a machine path could not be restored exactly."""
    paths = [p for p in paths if p.resolve() != Path(__file__).resolve()]
    for p in paths:
        data = p.read_bytes()
        if (b"<repo>" in data or b"<home>" in data) and redact(data) != data:
            sys.exit(f"{p} holds both a placeholder and a machine path; nothing changed")
    n = 0
    for p in paths:
        data = p.read_bytes()
        new = redact(data)
        if new != data:
            p.write_bytes(new)
            n += 1
    print(f"replaced machine paths in {n} files")


if __name__ == "__main__":
    if "--published" in sys.argv:
        sys.exit(0 if verify_published() else 1)
    if "--redact" in sys.argv:
        if not verify():
            sys.exit("frozen files do not match before redaction; nothing changed")
        files = [Path(l) for l in sys.stdin.read().splitlines() if l.strip()]
        redact_tree([f for f in files if f.is_file()])
        ok = verify()
        if ok:
            write_published()
        sys.exit(0 if ok else 1)
    sys.exit(0 if verify() else 1)
