"""Chapter 11, new topic: signed events to a tenant's system, checked for forgery, age, and repeats.

    python3 labs/ch11/events.py
"""

from __future__ import annotations

import hashlib
import hmac
import json


def sign(secret: bytes, sent_at: int, body: str) -> str:
    return hmac.new(secret, f"{sent_at}.{body}".encode(), hashlib.sha256).hexdigest()


class Receiver:
    def __init__(self, secrets: list[bytes], max_age: int = 300):
        self.secrets, self.max_age, self.seen = secrets, max_age, set()

    def accept(self, body: str, sent_at: int, signature: str, now: int) -> str:
        if not any(hmac.compare_digest(sign(s, sent_at, body), signature) for s in self.secrets):
            return "rejected: bad signature"
        if abs(now - sent_at) > self.max_age:
            return "rejected: too old"
        event = json.loads(body)                    # parsed only after the signature is checked
        if event["id"] in self.seen:
            return "repeat: ignored"
        self.seen.add(event["id"])
        return "accepted"


def run() -> list[tuple[str, str]]:
    old, new = b"secret-old", b"secret-new"
    r = Receiver([old, new])                        # both accepted while the secret is rotated
    body = json.dumps({"id": "evt-1", "type": "invoice.issued", "ref": "INV-00201"})
    good = sign(old, 1000, body)
    changed = body.replace("00201", "00999")
    return [("first delivery", r.accept(body, 1000, good, 1002)),
            ("delivered again", r.accept(body, 1000, good, 1010)),
            ("body altered", r.accept(changed, 1000, good, 1010)),
            ("replayed next day", r.accept(body, 1000, good, 87_400)),
            ("time rewritten", r.accept(body, 87_400, good, 87_400)),
            ("signed with new secret", r.accept(body.replace("evt-1", "evt-2"), 2000,
                                                sign(new, 2000, body.replace("evt-1", "evt-2")), 2000))]


if __name__ == "__main__":
    for what, result in run():
        print(f"{what:<24} {result}")
