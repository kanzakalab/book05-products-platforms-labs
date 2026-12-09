"""Self-service tenant onboarding as an API: declare the tenant you want, apply as often as you like,
resume after a failure, and activate only when every check passes.

    python3 labs/ch11/platform_api.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch02.tenancy import DEFAULTS, REQUIRED  # noqa: E402

STEPS = ["key", "config", "documents", "golden set", "leakage suite", "limits"]
MIN_GOLDEN = 30


class Platform:
    def __init__(self, fail_once: str | None = None):
        self.tenants, self.fail_once, self.actions = {}, fail_once, []

    def apply(self, spec: dict, key: str) -> dict:
        """Bring the tenant to the declared state. `key` identifies this request; a repeat returns the
        same tenant and changes nothing that is already done."""
        name = spec["name"]
        t = self.tenants.setdefault(name, {"done": [], "status": "pending", "requests": set()})
        t["requests"].add(key)
        for step in STEPS:
            if step in t["done"]:
                continue
            if self.fail_once == step:
                self.fail_once = None
                return self.status(name, f"failed at {step}: try again")
            problem = self.check(step, spec)
            if problem:
                return self.status(name, f"blocked at {step}: {problem}")
            self.actions.append((name, step))
            t["done"].append(step)
        t["status"] = "active"
        return self.status(name, "active")

    def check(self, step: str, spec: dict) -> str | None:
        config = {**DEFAULTS, **spec.get("config", {})}
        if step == "config":
            missing = [k for k in REQUIRED if config[k] is None]
            return f"missing {', '.join(missing)}" if missing else None
        if step == "golden set" and spec.get("golden_cases", 0) < MIN_GOLDEN:
            return f"{spec.get('golden_cases', 0)} cases, need {MIN_GOLDEN}"
        if step == "leakage suite" and spec.get("leaks", 0):
            return f"{spec['leaks']} leaks"
        return None

    def status(self, name: str, message: str) -> dict:
        t = self.tenants[name]
        return {"tenant": name, "status": t["status"], "done": len(t["done"]), "message": message}


NODI = {"name": "nodi", "config": {"signature": "Nodi Pharmacy Help"}, "golden_cases": 12}
FIXED = {"name": "nodi", "config": {"signature": "Nodi Pharmacy Help", "handoff_queue": "nodi-desk"},
         "golden_cases": 45}


def onboarding() -> list[dict]:
    p = Platform(fail_once="documents")
    log = [p.apply(NODI, "req-1"), p.apply(FIXED, "req-2"), p.apply(FIXED, "req-3"), p.apply(FIXED, "req-3")]
    log.append({"actions performed": len(p.actions), "distinct": len(set(p.actions))})
    return log


if __name__ == "__main__":
    for row in onboarding():
        print(row)
