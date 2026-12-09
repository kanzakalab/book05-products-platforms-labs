"""Chapter 11, exercise 4: two concurrent applies for one tenant perform each step once.

    python3 labs/solutions/s11_concurrent.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import threading  # noqa: E402

from ch11.platform_api import FIXED, Platform  # noqa: E402


def run(callers: int = 2) -> dict:
    p, lock = Platform(), threading.Lock()

    def call(n: int) -> None:
        with lock:                                          # one apply per tenant at a time
            p.apply(FIXED, f"req-{n}")

    threads = [threading.Thread(target=call, args=(n,)) for n in range(callers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return {"actions": len(p.actions), "distinct": len(set(p.actions)), "status": p.tenants["nodi"]["status"]}


if __name__ == "__main__":
    print(run())
