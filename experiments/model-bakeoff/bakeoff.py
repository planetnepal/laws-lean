"""Local-model bake-off for Phase 1 drafting (laws-lean-a8h.1).

Each candidate model reads Nepali clause text (the corpus's text_normalised where the extractor
repaired it) and drafts facts in the .rule vocabulary. The drafts are scored against rules already
signed off (status formal). Three tasks:

  F  fiscal: the facts of each F1 and F2 rule file (shares, bands, rates, surcharges): numbers read
     from Nepali. Scored by precision and recall over facts.
  L  LGOA s11: which Schedule 8 or 9 items a heading's functions fall under (the signed `names`
     facts). Precision and recall over facts.
  O  matter ontology: the relation between two schedule phrases (same, broader, overlaps; signed
     edges only). Label accuracy.

Each example in a prompt comes from a different file than the one asked. Prompts and responses
hold clause text, so they are written under runs/ (gitignored); only scores are committed.

Usage: .venv/bin/python experiments/model-bakeoff/bakeoff.py [--models a,b] [--limit N] [--out DIR]
"""

import argparse
import json
import os
import random
import re
import ssl
import sys
import threading
import time
import tomllib
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RULES = ROOT / "data/rules/np"
CORPUS = ROOT / "data/corpus/np"

MODELS = {
    # name: (base url, served model id, note)
    "mac-qwen4-35b-a3b": ("http://127.0.0.1:8008/v1", "mlx-community/Qwen4-35B-A3B-4bit", "macstudio rMLX 4-bit"),
    # The Spark endpoint is a private tailnet address, so it comes from the environment.
    "spark-qwen4-35b-a3b": (os.environ.get("BAKEOFF_SPARK_URL", ""), "gravitas-local", "DGX Spark vLLM NVFP4"),
    "ollama-qwen3.8-27b": ("http://127.0.0.1:11434/v1", "qwen3.8:27b", "macstudio Ollama"),
    "ollama-flint-40b-a2b": ("http://127.0.0.1:11434/v1", "flint:40b-a2b-qat-int4", "macstudio Ollama"),
    "ollama-qwen3.5-9b": ("http://127.0.0.1:11434/v1", "qwen3.5:9b", "macstudio Ollama"),
    "ollama-llama3.3-70b": ("http://127.0.0.1:11434/v1", "llama3.3:latest", "macstudio Ollama"),
}

LOG = None


def log(msg: str) -> None:
    line = f"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {msg}"
    print(line, flush=True)
    if LOG:
        with LOG.open("a", encoding="utf-8") as f:
            f.write(line + "\n")


# ---------- rules and corpus ----------

def read_rule(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    _, front, body = text.split("+++", 2)
    meta = tomllib.loads(front)
    facts = [norm(l.strip()[5:]) for l in body.splitlines() if l.strip().startswith("then ")]
    return {"path": path, "meta": meta, "facts": facts}


def norm(fact: str) -> str:
    return re.sub(r"\s+", "", fact).lower()


def signed(r: dict) -> bool:
    return r["meta"].get("status") == "formal"


def clauses(doc_dir: Path, name: str = "ne.jsonl") -> dict[str, str]:
    out = {}
    for line in (doc_dir / name).read_text(encoding="utf-8").splitlines():
        d = json.loads(line)
        out[d["id"]] = d.get("text_normalised") or d["text"]
    return out


def subtree(cl: dict[str, str], cid: str) -> str:
    keys = [k for k in cl if k == cid or k.startswith(cid + ".")]
    return "\n".join(f"{k}: {cl[k]}" for k in keys)


# ---------- tasks ----------

F_VOCAB = """Vocabulary (one fact per line, nothing else):
- share(SPLIT, LEVEL, PERCENT): of the revenue named in clause SPLIT, LEVEL (federation, province or local) receives PERCENT percent.
- holder(SPLIT, LEVEL): the level that collects the revenue and deposits the shares.
- band_to(FY, STATUS, BAND, RUPEES): income tax band BAND (a, b, c, ...) for taxpayer STATUS (individual or couple) runs up to RUPEES of taxable income.
- rate(FY, STATUS, BAND, PERCENT): the tax rate on that band.
- fixed(FY, STATUS, BAND, RUPEES): the lump sum the clause states as the tax on all income below band BAND.
- from_band_a(FY, STATUS, RUPEES): the tax on the first band (a) that the clause states it adds.
- surcharge_above(FY, STATUS, TIER, RUPEES): an additional tax applies to income above RUPEES; TIER is tier1 for the lower threshold, tier2 for the higher.
- surcharge_rate(FY, STATUS, TIER, KIND, PERCENT): the resulting rate above that threshold, written under both readings of the additional tax: KIND pct_of_rate (the addition is a percentage of the rate, e.g. 30 plus 20 percent of 30 = 36) and KIND percentage_points (the addition is added to the rate, e.g. 30 + 20 = 50).
Write numbers as plain integers (no commas, no Nepali digits)."""


def task_f(rng) -> list[dict]:
    igfa = clauses(CORPUS / "acts/np-igfa-2074")
    tasks = []
    f1 = [read_rule(p) for p in sorted((RULES / "f1").glob("*.rule"))]
    for r in f1:
        ex = next(x for x in f1 if x is not r)
        tasks.append(f_task(r, igfa, ex, igfa, "SPLIT is the clause id written with underscores, e.g. s5_2."))
    for fy in ("fy2082-83", "fy2083-84"):
        ita = clauses(CORPUS / "acts/np-income-tax-act-2058", f"ne.{fy}.jsonl")
        rs = [read_rule(p) for p in sorted((RULES / "f2" / fy).glob("*.rule"))]
        for r in rs:
            ex = next(x for x in rs if x is not r and x["facts"])
            fyid = fy.replace("-", "_")
            tasks.append(f_task(r, ita, ex, ita, f"FY is {fyid}. STATUS is individual for sch1.1.1 and couple for sch1.1.2."))
    return [t for t in tasks if t["gold"]]


def f_task(r, cl, ex, excl, hint) -> dict:
    cid = r["meta"]["source"]["clause"]
    ecid = ex["meta"]["source"]["clause"]
    prompt = (f"You read Nepali law and write facts.\n\n{F_VOCAB}\n{hint}\n\n"
              f"Example. Clause {ecid}:\n{subtree(excl, ecid)}\nFacts:\n" + "\n".join(ex["facts"]) +
              f"\n\nNow clause {cid}:\n{subtree(cl, cid)}\nFacts:")
    return {"task": "F", "id": r["meta"]["id"], "prompt": prompt, "gold": r["facts"], "kind": "facts"}


def task_l(rng) -> list[dict]:
    lgoa = clauses(CORPUS / "acts/local-government-operation-act-2074")
    con = clauses(CORPUS / "constitution/constitution-of-nepal-2072")
    items = "\n".join(f"item({s}, {k.split('.')[1]}): {con[k]}" for s in (8, 9)
                      for k in sorted((k for k in con if re.fullmatch(fr"sch{s}\.\d+", k)), key=lambda k: int(k.split(".")[1])))
    rs = [read_rule(p) for p in sorted((RULES / "c/lgoa").glob("*.rule"))]
    rs = [r for r in rs if signed(r) and any(f.startswith("names(") for f in r["facts"])]
    rng.shuffle(rs)
    ex = rs[0]
    out = []
    for r in rs[1:16]:
        out.append(l_task(r, ex, lgoa, items))
    return out


def l_task(r, ex, lgoa, items) -> dict:
    def head(rr):
        cid = rr["meta"]["source"]["clause"]
        return cid, cid.replace(".", "_")
    cid, h = head(r)
    ecid, eh = head(ex)
    egold = [f for f in ex["facts"] if f.startswith("names(")]
    prompt = ("You read Nepali law. Schedule 8 of the Constitution lists local-level powers and Schedule 9 lists "
              "concurrent federal, provincial and local powers:\n" + items +
              "\n\nA heading of the Local Government Operation Act s11 lists functions of a municipality. Name every "
              "Schedule 8 or 9 item that the heading's functions fall under, one fact per line, as "
              "names(HEADING, item(S, N)), and nothing else.\n\n"
              f"Example. Heading {eh}:\n{subtree(lgoa, ecid)}\nFacts:\n" + "\n".join(egold) +
              f"\n\nNow heading {h}:\n{subtree(lgoa, cid)}\nFacts:")
    gold = [f for f in r["facts"] if f.startswith("names(")]
    return {"task": "L", "id": r["meta"]["id"], "prompt": prompt, "gold": gold, "kind": "facts"}


def part(con, ref: str) -> str:
    cid, _, n = ref.partition("#")
    text = con[cid]
    if not n:
        return text
    parts = [p.strip(" ।") for p in text.split(",")]
    i = int(n) - 1
    return parts[i] if i < len(parts) else text


def task_o(rng) -> list[dict]:
    con = clauses(CORPUS / "constitution/constitution-of-nepal-2072")
    rs = [read_rule(p) for p in sorted((RULES / "c/ontology").glob("*.rule"))]
    by = {"same": [], "broader": [], "overlaps": []}
    for r in rs:
        m = re.match(r"Matter ontology edge e\d+: (\S+) (same|broader|overlaps) (\S+)", r["meta"]["title"])
        if signed(r) and m:
            by[m.group(2)].append((r, m.group(1), m.group(3)))
    for v in by.values():
        rng.shuffle(v)
    examples = [by[k].pop() for k in ("same", "broader", "overlaps")]
    ex_text = "\n".join(f"A: {part(con, a)}\nB: {part(con, b)}\nAnswer: {rel}"
                        for (r, a, b), rel in zip(examples, ("same", "broader", "overlaps")))
    out = []
    for k in ("same", "broader", "overlaps"):
        for r, a, b in by[k][:4]:
            prompt = ("You read Nepali constitutional schedules. Compare two listed powers A and B. Answer with one "
                      "word: same (they name the same matter), broader (A contains B), narrower (B contains A), "
                      "overlaps (they share part of a matter), or none.\n\n" + ex_text +
                      f"\n\nA: {part(con, a)}\nB: {part(con, b)}\nAnswer:")
            out.append({"task": "O", "id": r["meta"]["id"], "prompt": prompt, "gold": [k], "kind": "label"})
    return out


# ---------- model calls ----------

CTX = ssl.create_default_context()


def chat(base: str, model: str, prompt: str, timeout: int) -> tuple[str, float]:
    """One answer with thinking off on every backend.

    Ollama's OpenAI-compatible endpoint ignores `think: false` (the model spent the whole token budget
    thinking and returned empty content), so Ollama goes through its native /api/chat. vLLM's Qwen
    chat template thinks unless told not to (`enable_thinking`); the macstudio rMLX server does not
    think by default."""
    messages = [{"role": "user", "content": prompt}]
    if "11434" in base:
        url = base.removesuffix("/v1") + "/api/chat"
        body = {"model": model, "messages": messages, "think": False, "stream": False,
                "options": {"temperature": 0, "num_predict": 1500}}
    else:
        url = base + "/chat/completions"
        body = {"model": model, "messages": messages, "temperature": 0, "max_tokens": 1500, "stream": False,
                "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    done = threading.Event()

    def beat():
        while not done.wait(30):
            log(f"  waiting on {model} ({time.time() - t0:.0f}s)")
    threading.Thread(target=beat, daemon=True).start()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as resp:
            d = json.loads(resp.read())
    finally:
        done.set()
    msg = d["message"] if "message" in d else d["choices"][0]["message"]
    text = msg.get("content") or ""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    return text, time.time() - t0


def parse_facts(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        line = line.strip().strip("`").lstrip("-* ").strip()
        line = re.sub(r"^then\s+", "", line)
        if re.fullmatch(r"[a-z_]+\(.*\)", line):
            out.append(norm(line))
    return out


def parse_label(text: str) -> str:
    m = re.search(r"\b(same|broader|narrower|overlaps|none)\b", text.lower())
    return m.group(1) if m else ""


# ---------- main ----------

def main() -> int:
    global LOG
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--limit", type=int, default=0, help="tasks per model (0 = all), for a smoke test")
    ap.add_argument("--out", default=str(ROOT / "runs" / ("bakeoff-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))))
    ap.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    LOG = out / "bakeoff.log"
    log(f"log: {LOG}")
    rng = random.Random(20261216)
    tasks = task_f(rng) + task_l(rng) + task_o(rng)
    if a.limit:
        tasks = tasks[:a.limit]
    log(f"tasks: {len(tasks)} (F {sum(t['task'] == 'F' for t in tasks)}, L {sum(t['task'] == 'L' for t in tasks)}, "
        f"O {sum(t['task'] == 'O' for t in tasks)})")
    status = 0
    for name in a.models.split(","):
        base, model, note = MODELS[name]
        if not base:
            log(f"model {name}: skipped, no endpoint (set BAKEOFF_SPARK_URL)")
            continue
        resp_path = out / f"{name}.jsonl"
        done_ids = set()
        if resp_path.exists():
            done_ids = {json.loads(l)["id"] for l in resp_path.read_text(encoding="utf-8").splitlines() if l}
        log(f"model {name} ({note}): start, {len(done_ids)} already done")
        t_model = time.time()
        fails = 0
        for i, t in enumerate(tasks, 1):
            if t["id"] in done_ids:
                continue
            try:
                text, secs = chat(base, model, t["prompt"], a.timeout)
                err = None
            except Exception as e:  # recorded per task; the run goes on
                text, secs, err = "", 0.0, f"{type(e).__name__}: {e}"
                fails += 1
            rec = {"id": t["id"], "task": t["task"], "kind": t["kind"], "gold": t["gold"],
                   "response": text, "secs": round(secs, 1), "error": err, "prompt": t["prompt"]}
            with resp_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            log(f"  {name} {i}/{len(tasks)} {t['id']}: {'ERROR ' + err if err else f'{secs:.1f}s'}")
            if fails >= 5 and fails == i:
                log(f"model {name}: first 5 calls failed, skipping the rest")
                status = 1
                break
        log(f"model {name}: end, {time.time() - t_model:.0f}s, {fails} errors")
    log("DONE" if status == 0 else "DONE with skipped models")
    return status


if __name__ == "__main__":
    sys.exit(main())
