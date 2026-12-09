"""Chapter 3, exercise 4: a unique constraint holds when two threads insert the same events.

    python3 labs/solutions/s03_sqlite.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import sqlite3  # noqa: E402
import tempfile  # noqa: E402
import threading  # noqa: E402


def run(events: int = 200) -> dict:
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder) / "meter.db")
        with sqlite3.connect(path) as db:
            db.execute("CREATE TABLE usage (event_id TEXT PRIMARY KEY, tokens INTEGER)")
        db.close()
        refused = []

        def deliver() -> None:
            conn = sqlite3.connect(path, timeout=30)
            for i in range(events):
                try:
                    with conn:
                        conn.execute("INSERT INTO usage VALUES (?, ?)", (f"e{i}", 100))
                except sqlite3.IntegrityError:
                    refused.append(i)
            conn.close()

        threads = [threading.Thread(target=deliver) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        conn = sqlite3.connect(path)
        rows = conn.execute("SELECT COUNT(*) FROM usage").fetchone()[0]
        conn.close()
    return {"deliveries": 2 * events, "rows": rows, "refused": len(refused)}


if __name__ == "__main__":
    print(run())
