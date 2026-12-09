"""Chapter 3, cross-book topic: Ledgerline's own invoice to Meghdut must arrive in MDX-1, the e-invoice
format Ledgerline built for Meghdut (VAT per line, rounded half away from zero to the poisha; the
invoice total is the sum of line totals; credit notes use negative quantities).

    python3 labs/ch03/mdx.py
"""

from __future__ import annotations


def vat_half_away(net_poisha: int, percent: int = 15) -> int:
    """VAT on one line, half away from zero, in integers (works for credit lines too)."""
    sign = -1 if net_poisha < 0 else 1
    return sign * ((2 * abs(net_poisha) * percent + 100) // 200)


LINES = [("PolicyDesk plan, monthly fee", 1, 1_500_000), ("Questions beyond the plan", 1_930, 180),
         ("Voice minutes", 30, 1_311), ("Extra evaluation run", 1, 2_070)]                 # description, quantity, unit price in poisha (placeholders)


def mdx1(lines=LINES) -> dict:
    rows = []
    for desc, qty, price in lines:
        net = qty * price
        vat = vat_half_away(net)
        rows.append({"desc": desc, "qty": qty, "net": net, "vat": vat, "total": net + vat})
    return {"lines": rows, "total": sum(r["total"] for r in rows)}


def vat_on_total(lines=LINES) -> int:
    """The way the meter's first invoice computed it: VAT once, on the whole net."""
    net = sum(q * p for _, q, p in lines)
    return net + vat_half_away(net)


def validate(doc: dict) -> list[str]:
    """The MDX-1 checks Meghdut's intake runs on every supplier's document."""
    errors = []
    for i, r in enumerate(doc["lines"], 1):
        if r["vat"] != vat_half_away(r["net"]):
            errors.append(f"line {i}: VAT not per-line half away from zero")
        if r["total"] != r["net"] + r["vat"]:
            errors.append(f"line {i}: total is not net plus VAT")
    if doc["total"] != sum(r["total"] for r in doc["lines"]):
        errors.append("invoice total is not the sum of line totals")
    return errors


def credit_note(doc: dict, line_no: int, qty: int) -> dict:
    """Correct an accepted invoice by crediting part of one line with a negative quantity."""
    r = doc["lines"][line_no - 1]
    return mdx1([(r["desc"], -qty, r["net"] // r["qty"])])


if __name__ == "__main__":
    doc = mdx1()
    for r in doc["lines"]:
        print(f"{r['desc']:<30} net {r['net']:>9} vat {r['vat']:>7} total {r['total']:>9}")
    print("MDX-1 total:", doc["total"], " VAT once on the whole:", vat_on_total(),
          " difference:", vat_on_total() - doc["total"])
    print("validation:", validate(doc) or "accepted")
    patched = {**doc, "total": vat_on_total()}
    print("total from VAT on the whole:", validate(patched))
    cn = credit_note(doc, 2, 30)
    print("credit note for 30 questions:", cn["lines"][0], "accepted" if not validate(cn) else validate(cn))
