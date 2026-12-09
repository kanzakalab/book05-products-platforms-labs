"""Chapter 2, new topic: rebuilding one tenant's index while it is being searched and changed.

    python3 labs/ch02/rebuild.py
"""

from __future__ import annotations


class TenantIndex:
    """Each tenant reads through a pointer to one version of its index."""

    def __init__(self):
        self.versions: dict[tuple[str, int], dict[str, str]] = {}
        self.live: dict[str, int] = {}
        self.building: dict[str, int] = {}

    def create(self, tenant: str, docs: dict[str, str]) -> None:
        self.versions[(tenant, 1)] = dict(docs)
        self.live[tenant] = 1

    def start_rebuild(self, tenant: str) -> list[str]:
        self.building[tenant] = self.live[tenant] + 1
        self.versions[(tenant, self.building[tenant])] = {}
        return sorted(self.versions[(tenant, self.live[tenant])])

    def copy(self, tenant: str, doc_id: str) -> None:
        source = self.versions[(tenant, self.live[tenant])]
        if doc_id in source:
            self.versions[(tenant, self.building[tenant])][doc_id] = source[doc_id]

    def write(self, tenant: str, doc_id: str, text: str | None, dual: bool = True) -> None:
        """A change during a rebuild goes to the live version and, with `dual`, to the one being built."""
        targets = [self.live[tenant]] + ([self.building[tenant]] if dual and tenant in self.building else [])
        for v in targets:
            if text is None:
                self.versions[(tenant, v)].pop(doc_id, None)
            else:
                self.versions[(tenant, v)][doc_id] = text

    def verify(self, tenant: str) -> list[str]:
        old = self.versions[(tenant, self.live[tenant])]
        new = self.versions[(tenant, self.building[tenant])]
        return sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))

    def switch(self, tenant: str) -> str:
        wrong = self.verify(tenant)
        if wrong:
            return f"refused: {len(wrong)} documents differ"
        self.live[tenant] = self.building.pop(tenant)
        return "switched"

    def rollback(self, tenant: str) -> None:
        self.live[tenant] -= 1

    def get(self, tenant: str, doc_id: str) -> str | None:
        return self.versions[(tenant, self.live[tenant])].get(doc_id)


def run(dual: bool) -> dict:
    index = TenantIndex()
    index.create("meghdut", {f"D{i}": "old" for i in range(6)})
    index.create("nodi", {"N1": "nodi text"})
    todo = index.start_rebuild("meghdut")
    for n, doc_id in enumerate(todo):
        index.copy("meghdut", doc_id)
        if n == 2:                                          # changes arrive half-way through
            index.write("meghdut", "D0", "new", dual)       # already copied
            index.write("meghdut", "D1", None, dual)        # already copied
            index.write("meghdut", "D5", "new", dual)       # not yet copied
    differing = index.verify("meghdut")
    return {"differ": differing, "switch": index.switch("meghdut"), "nodi untouched": index.get("nodi", "N1")}


if __name__ == "__main__":
    print("writes to the live version only:", run(False))
    print("writes to both versions:        ", run(True))
