"""Chapter 7, exercise 2: the server refuses a second refund request for one invoice, with a reason.

    python3 labs/solutions/s07_duplicate.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

def accept(requests: dict[str, str], request_id: str, invoice: str) -> str:
    if request_id in requests.values():
        return "accepted"                                   # the same request, sent again
    if invoice in requests:
        return f"refused: {invoice} already has a refund request"
    requests[invoice] = request_id
    return "accepted"


def run() -> list[str]:
    seen: dict[str, str] = {}
    return [accept(seen, "r1", "INV-00201"), accept(seen, "r1", "INV-00201"), accept(seen, "r2", "INV-00201")]


if __name__ == "__main__":
    for line in run():
        print(line)
