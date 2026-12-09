"""Chapter 9, further experiments: lineage from a withdrawn document, freshness, small-group
aggregates, and finding stores nobody listed.

    python3 labs/ch09/deeper.py
"""

from __future__ import annotations

LINEAGE = {"returns-table": {"row-1": ["MG-RET-01"], "row-2": ["MG-RET-02"], "row-3": ["MG-INT-01"]},
           "faq-drafts": {"faq-1": ["MG-RET-01", "MG-LOY-01"], "faq-2": ["POL-REFUND-01"]},
           "search-index": {"chunk-9": ["MG-INT-01"], "chunk-10": ["MG-RET-01"]}}


def affected(doc_id: str) -> list[tuple[str, str]]:
    """Every derived row built from a source document."""
    return sorted((store, row) for store, rows in LINEAGE.items() for row, sources in rows.items() if doc_id in sources)


def serve(built_day: int, today: int, promise_days: int) -> str:
    age = today - built_day
    return "fresh" if age <= promise_days else f"stale: {age} days old, promised {promise_days}"


def aggregate(values: dict[str, int], minimum: int = 5) -> str:
    """A cross-tenant average, only when enough tenants are in it."""
    if len(values) < minimum:
        return f"refused: {len(values)} tenants, need {minimum}"
    return f"{sum(values.values()) / len(values):.1f}"


def inferred(values: dict[str, int], me: str) -> float:
    """What one of two tenants learns about the other from their average."""
    return 2 * (sum(values.values()) / 2) - values[me]


INFRASTRUCTURE = ["documents", "index", "cache", "conversations", "traces", "eval results", "returns-table"]
SUITE = ["index", "cache", "conversations", "traces", "eval results"]
NO_TENANT_DATA = {"documents"}


def uncovered(stores: list[str] = INFRASTRUCTURE, suite: list[str] = SUITE) -> list[str]:
    """Stores that exist and are probed by nothing."""
    return [s for s in stores if s not in suite]


if __name__ == "__main__":
    print("built from MG-INT-01:", affected("MG-INT-01"))
    print("built from MG-RET-01:", affected("MG-RET-01"))
    print(serve(10, 11, 1), "|", serve(10, 14, 1))
    two = {"meghdut": 7, "nodi": 3}
    print("two tenants:", aggregate(two), "| nodi infers meghdut's value:", inferred(two, "nodi"))
    print("stores nobody probes:", uncovered())
