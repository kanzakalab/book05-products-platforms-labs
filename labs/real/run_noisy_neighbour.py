"""Chapter 0 on real tools: a noisy neighbour on a real model server, FIFO against fair queueing.

A small gateway sits in front of a real model server that answers one request at a time. Ledgerline's staff ask
questions at random (Poisson) for the whole run; Meghdut drops a batch of BATCH questions at BATCH_AT seconds.
The gateway serves either first in, first out, or by taking turns between the tenants' queues. Each question is
a real call to the model. Waits are measured from a question's arrival to the start of its call.

    python3 labs/real/run_noisy_neighbour.py     # needs a local Ollama; writes measured_noisy_neighbour.json
"""

from __future__ import annotations

import json
import os
import random
import threading
import time
import urllib.request
from collections import deque
from pathlib import Path

URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("POLICYDESK_CHAT_MODEL", "qwen2.5:3b")
OUT = Path(__file__).with_name("measured_noisy_neighbour.json")
SECONDS, RATE, BATCH, BATCH_AT = 60, 1.0, 300, 10.0


def call(n: int) -> None:
    body = {"model": MODEL, "prompt": f"Question {n}: how long is the refund window? Answer in one short sentence.",
            "stream": False, "keep_alive": "10m", "options": {"num_predict": 16, "temperature": 0}}
    req = urllib.request.Request(f"{URL}/api/generate", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        resp.read()


def run(policy: str, seed: int = 5) -> dict:
    rng = random.Random(seed)
    arrivals, t = [], 0.0
    while t < SECONDS:
        t += rng.expovariate(RATE)
        arrivals.append((t, "ledgerline"))
    arrivals += [(BATCH_AT, "meghdut")] * BATCH
    arrivals.sort(key=lambda a: a[0])
    queues = {"ledgerline": deque(), "meghdut": deque()}
    fifo, lock, done = deque(), threading.Condition(), {"feeding": True}
    waits = {"ledgerline": [], "meghdut": []}
    finished = {"meghdut": 0.0}
    start = time.monotonic()

    def feed() -> None:
        for due, tenant in arrivals:
            time.sleep(max(0.0, start + due - time.monotonic()))
            with lock:
                item = (start + due, tenant)
                (fifo if policy == "fifo" else queues[tenant]).append(item)
                lock.notify()
        with lock:
            done["feeding"] = False
            lock.notify()

    def serve() -> None:
        turn, n = 0, 0
        while True:
            with lock:
                while not fifo and not any(queues.values()) and done["feeding"]:
                    lock.wait()
                if not fifo and not any(queues.values()):
                    return
                if policy == "fifo":
                    arrived, tenant = fifo.popleft()
                else:
                    order = ("ledgerline", "meghdut")
                    q = queues[order[turn % 2]] or queues[order[(turn + 1) % 2]]
                    turn += 1
                    arrived, tenant = q.popleft()
            waits[tenant].append(time.monotonic() - arrived)
            call(n)
            n += 1
            if tenant == "meghdut":
                finished["meghdut"] = time.monotonic() - start

    threads = [threading.Thread(target=feed), threading.Thread(target=serve)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    lw = sorted(waits["ledgerline"])
    return {"policy": policy, "ledgerline questions": len(lw), "ledgerline p50 wait s": round(lw[len(lw) // 2], 2),
            "ledgerline p95 wait s": round(lw[int(0.95 * (len(lw) - 1))], 2),
            "meghdut batch done at s": round(finished["meghdut"], 1)}


def main() -> dict:
    call(-1)
    t0 = time.monotonic()
    for n in range(20):
        call(-100 - n)
    service = (time.monotonic() - t0) / 20
    result = {"model": MODEL, "service_s": round(service, 3), "batch": BATCH,
              "runs": [run("fifo"), run("fair")]}
    OUT.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1))
    return result


if __name__ == "__main__":
    main()
