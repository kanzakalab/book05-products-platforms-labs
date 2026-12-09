"""Chapter 5, exercise 3: the worker dies between the action and writing the key; only a receiver that
rejects a repeated key saves the customer from paying twice.

    python3 labs/solutions/s05_receiver.py
"""

from __future__ import annotations


class PaymentSystem:
    def __init__(self, honours_keys: bool):
        self.honours_keys, self.keys, self.payments = honours_keys, set(), 0

    def refund(self, key: str) -> None:
        if self.honours_keys and key in self.keys:
            return
        self.keys.add(key)
        self.payments += 1


def crash_then_resume(honours_keys: bool) -> int:
    system, agent_record = PaymentSystem(honours_keys), set()
    for attempt in range(2):
        if "s1:refund" not in agent_record:
            system.refund("s1:refund")
            if attempt == 0:
                continue                                 # died before the agent wrote the key
            agent_record.add("s1:refund")
    return system.payments


if __name__ == "__main__":
    print({"agent-side record only": crash_then_resume(False), "receiver honours the key": crash_then_resume(True)})
