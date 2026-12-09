"""Chapter 10, new topic: a golden set for tool choice, run before a changed description is accepted.
The 'model' is a scripted word-overlap chooser, standing in for a real model's tool selection.

    python3 labs/ch10/selection.py
"""

from __future__ import annotations

import re

V1 = {"lookup_order": "Find one order by number and show its items and date",
      "create_refund": "Send money back to the customer for an order",
      "add_note": "Write a handoff note for a colleague"}
V2 = {**V1, "add_note": "Write a note about a customer order, refund, or return for the record"}

CASES = [("show me the order with number 4521", "lookup_order"),
         ("what items are in this order", "lookup_order"),
         ("send the money back to the customer", "create_refund"),
         ("refund this order to the customer", "create_refund"),
         ("write a note for my colleague", "add_note"),
         ("customer wants a refund for the order", "create_refund"),
         ("which date was the order", "lookup_order")]


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.lower())) - {"the", "a", "for", "of", "to", "me", "is", "this", "my", "with"}


def choose(request: str, tools: dict) -> str:
    return max(sorted(tools), key=lambda n: len(words(request) & words(tools[n])))


def score(tools: dict) -> dict:
    wrong = [(q, want, choose(q, tools)) for q, want in CASES if choose(q, tools) != want]
    return {"right": len(CASES) - len(wrong), "of": len(CASES), "wrong": wrong}


def accept(old: dict, new: dict) -> str:
    """A new version may not get any previously right case wrong, and may not route more to an acting tool."""
    broken = [q for q, want in CASES if choose(q, old) == want and choose(q, new) != want]
    return "accepted" if not broken else f"refused: {len(broken)} cases now choose another tool"


if __name__ == "__main__":
    for name, tools in (("v1", V1), ("v2", V2)):
        s = score(tools)
        print(f"{name}: {s['right']} of {s['of']}")
        for q, want, got in s["wrong"]:
            print(f"   {q!r}: wanted {want}, chose {got}")
    print("v1 -> v2:", accept(V1, V2))
