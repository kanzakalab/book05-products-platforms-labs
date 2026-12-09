"""Chapter 12, exercise 3: two adapters that keep the contract and one that overruns its tokens.

    python3 labs/solutions/s12_adapters.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ch12.decide import conforms  # noqa: E402


def by_words(prompt: str, limit: int) -> dict:
    words = prompt.split()[:limit]
    return {"text": " ".join(words), "tokens": len(words)}


def fixed_reply(prompt: str, limit: int) -> dict:
    return {"text": "ok", "tokens": 1}


def overrun(prompt: str, limit: int) -> dict:
    return {"text": prompt, "tokens": limit + 1}


def run() -> dict:
    return {f.__name__: conforms(f) for f in (by_words, fixed_reply, overrun)}


if __name__ == "__main__":
    print(run())
