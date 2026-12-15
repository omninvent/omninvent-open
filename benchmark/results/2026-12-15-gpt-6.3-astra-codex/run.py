#!/usr/bin/env python3
"""Run each case in its own fresh, isolated Codex session. Safe to re-run: finished cases are skipped.
usage: python3 run.py [--only c001,c002] [--workers 3] [--timeout 900]"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
TASK = open(os.path.join(HERE, "TASK.md")).read()

def parse(text):
    for line in reversed(text.strip().splitlines()):
        m = re.search(r"\{.*\}", line)
        if m:
            try:
                d = json.loads(m.group(0))
                if isinstance(d.get("faulty"), bool):
                    return d
            except ValueError:
                pass
    return None

def one(cid, timeout):
    res = os.path.join(OUT, cid + ".json")
    if os.path.exists(res):
        return cid, "skip"
    work = tempfile.mkdtemp(prefix="obr-" + cid + "-")
    shutil.copytree(os.path.join(HERE, "cases", cid), os.path.join(work, "case"))
    shutil.copytree(os.path.join(HERE, "bases"), os.path.join(work, "bases"))
    last = os.path.join(OUT, cid + ".last.txt")
    log = os.path.join(OUT, cid + ".log")
    t0 = time.time()
    try:
        with open(log, "w") as lf:
            p = subprocess.run(["codex", "exec", "-C", work, "--skip-git-repo-check", "--ephemeral",
                                "-s", "workspace-write", "-o", last, TASK],
                               stdout=lf, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=timeout)
        text = open(last).read() if os.path.exists(last) else ""
        d = parse(text)
        status = "ok" if d else "noanswer"
    except subprocess.TimeoutExpired:
        d, status = None, "timeout"
    finally:
        shutil.rmtree(work, ignore_errors=True)
    if d:  # only a real answer is saved, so failures are retried on the next run
        d = {"id": cid, "faulty": d["faulty"], "step": d.get("step"), "reason": d.get("reason"),
             "seconds": round(time.time() - t0)}
        json.dump(d, open(res, "w"), ensure_ascii=False)
    return cid, status

def main():
    a = argparse.ArgumentParser(); a.add_argument("--only"); a.add_argument("--workers", type=int, default=3)
    a.add_argument("--timeout", type=int, default=900); a = a.parse_args()
    ids = a.only.split(",") if a.only else sorted(os.listdir(os.path.join(HERE, "cases")))
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(a.workers) as ex:
        for cid, st in ex.map(lambda c: one(c, a.timeout), ids):
            print(cid, st, flush=True)
    done = sorted(f for f in os.listdir(OUT) if re.fullmatch(r"c\d{3}\.json", f))
    with open(os.path.join(HERE, "predictions.jsonl"), "w") as f:
        for d in done:
            f.write(open(os.path.join(OUT, d)).read() + "\n")
    print(f"answered {len(done)} of {len(os.listdir(os.path.join(HERE, 'cases')))} -> predictions.jsonl")

if __name__ == "__main__":
    main()
