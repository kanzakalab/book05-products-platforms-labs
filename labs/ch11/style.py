"""Chapter 11, cross-book topic: a tenant's style rules travel with its golden set. Meghdut's stores
read Bangla answers with Bangla digits (the auditor's rule); Nodi's pharmacists need medicine names
left in English.

    python3 labs/ch11/style.py
"""

from __future__ import annotations

import re

BN_DIGIT = re.compile("[০-৯]")
RULES = {
    "meghdut": [("bangla digits in bangla answers",
                 lambda a: a["lang"] != "bn" or not re.search(r"[0-9]", a["text"]))],
    "nodi": [("medicine names in english",
              lambda a: all(name in a["text"] for name in a.get("medicines", [])))],
}


def check(tenant: str, answer: dict) -> list[str]:
    return [name for name, ok in RULES.get(tenant, []) if not ok(answer)]


ANSWERS = [
    ("meghdut", {"lang": "bn", "text": "ফেরত ৭ দিনের মধ্যে"}),
    ("meghdut", {"lang": "bn", "text": "ফেরত 7 দিনের মধ্যে"}),
    ("nodi", {"lang": "bn", "text": "Paracetamol ফেরত হবে না 3 দিন পর",
              "medicines": ["Paracetamol"]}),
    ("nodi", {"lang": "bn", "text": "প্যারাসিটামল ফেরত হবে না",
              "medicines": ["Paracetamol"]}),
]


def run(product_wide: bool) -> list[list[str]]:
    """With `product_wide`, every tenant's rules apply to every answer, as a single shared rubric would."""
    out = []
    for tenant, answer in ANSWERS:
        tenants = list(RULES) if product_wide else [tenant]
        out.append(sorted(set(sum((check(t, answer) for t in tenants), []))))
    return out


if __name__ == "__main__":
    for label, wide in (("per tenant", False), ("one rubric for all", True)):
        print(label + ":")
        for (tenant, _), found in zip(ANSWERS, run(wide)):
            print(f"  {tenant:<8} {found or 'pass'}")
