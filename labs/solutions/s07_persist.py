"""Chapter 7, exercise 4: an outbox in SQLite survives the process ending.

    python3 labs/solutions/s07_persist.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import sqlite3  # noqa: E402
import tempfile  # noqa: E402


def run() -> dict:
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "outbox.db")
        first = sqlite3.connect(path)
        with first:
            first.execute("CREATE TABLE outbox (id TEXT PRIMARY KEY, body TEXT)")
            first.executemany("INSERT INTO outbox VALUES (?, ?)", [(f"n{i}", "note") for i in range(3)])
        first.close()                                       # the app is killed here
        second = sqlite3.connect(path)
        before = second.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
        with second:
            second.execute("DELETE FROM outbox WHERE id = ?", ("n0",))     # acknowledged by the server
        after = second.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
        second.close()
    return {"after restart": before, "after one acknowledgement": after}


if __name__ == "__main__":
    print(run())
