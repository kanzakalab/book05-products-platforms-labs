"""An offline shop app: a synced copy of policy documents with versions and deletions, answers that
say how old they are, and an outbox that syncs without losing or repeating anything.

    python3 labs/ch07/offline.py
"""

from __future__ import annotations

import random


class Server:
    def __init__(self):
        self.version, self.docs, self.received = 0, {}, {}

    def publish(self, doc_id: str, text: str | None) -> None:
        """A new text, or None to delete. Each change gets the next version number."""
        self.version += 1
        self.docs[doc_id] = (self.version, text)

    def changes(self, since: int) -> list[tuple[str, int, str | None]]:
        return sorted(((d, v, t) for d, (v, t) in self.docs.items() if v > since), key=lambda c: c[1])

    def accept(self, item_id: str, body: str) -> None:
        self.received.setdefault(item_id, body)


class App:
    def __init__(self, tombstones: bool = True):
        self.copy, self.seen, self.synced_day, self.outbox = {}, 0, 0, {}
        self.tombstones = tombstones

    def pull(self, server: Server, day: int) -> None:
        for doc_id, version, text in server.changes(self.seen):
            if text is not None:
                self.copy[doc_id] = text
            elif self.tombstones:
                self.copy.pop(doc_id, None)
            self.seen = version
        self.synced_day = day

    def answer(self, doc_id: str, day: int, max_age: int = 7) -> str:
        if doc_id not in self.copy:
            return "not available offline"
        age = day - self.synced_day
        if age > max_age:
            return "too old to answer: connect to update"
        return f"{self.copy[doc_id]} (as of {age} days ago)"

    def push(self, server: Server, rng: random.Random, loss: float) -> None:
        """Send every queued item. The request or the reply can be lost; an item leaves the outbox only
        when the reply arrives."""
        for item_id, body in list(self.outbox.items()):
            if rng.random() < loss:
                continue                                    # request lost
            server.accept(item_id, body)
            if rng.random() < loss:
                continue                                    # reply lost: the app will send it again
            del self.outbox[item_id]


def deletion(tombstones: bool) -> str:
    server, app = Server(), App(tombstones)
    server.publish("POL-PAY-01", "bKash refunds within 2 working days.")
    server.publish("OFFER-EID", "10 percent off annual plans.")
    app.pull(server, day=1)
    server.publish("OFFER-EID", None)
    app.pull(server, day=2)
    return app.answer("OFFER-EID", day=2)


def staleness() -> list[str]:
    server, app = Server(), App()
    server.publish("POL-PAY-01", "bKash refunds within 2 working days.")
    app.pull(server, day=1)
    server.publish("POL-PAY-01", "bKash refunds within 3 working days.")
    return [app.answer("POL-PAY-01", day=d) for d in (3, 12)]


def flaky_sync(loss: float = 0.4, items: int = 200, seed: int = 15) -> dict:
    rng = random.Random(seed)
    server, app = Server(), App()
    app.outbox = {f"note-{i:03d}": "shop note" for i in range(items)}
    rounds = 0
    while app.outbox:
        app.push(server, rng, loss)
        rounds += 1
    return {"queued": items, "stored on server": len(server.received), "rounds": rounds}


def delta_size(docs: int = 400, changed: int = 6, kb: int = 3) -> dict:
    """Kilobytes to bring a shop up to date: everything, or only what changed."""
    server, app = Server(), App()
    for i in range(docs):
        server.publish(f"D-{i:03d}", "text")
    app.pull(server, 1)
    for i in range(changed):
        server.publish(f"D-{i:03d}", "new text")
    return {"full download KB": docs * kb, "changes only KB": len(server.changes(app.seen)) * kb}


if __name__ == "__main__":
    print("withdrawn offer, no tombstones:  ", deletion(False))
    print("withdrawn offer, with tombstones:", deletion(True))
    for line in staleness():
        print("stale copy:", line)
    print("sync over a lossy link:", flaky_sync())
    print("download:", delta_size())
