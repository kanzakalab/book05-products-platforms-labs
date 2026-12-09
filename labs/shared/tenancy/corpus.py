"""Two tenants' documents: Ledgerline's policies and Meghdut Retail's store-support procedures.
They share vocabulary (refund, return, bKash, days) on purpose, because real tenants do."""

from __future__ import annotations

DOCS = [
    # Ledgerline: the six policies PolicyDesk has answered from since Book 4.
    {"id": "POL-REFUND-01", "tenant": "ledgerline", "title": "Monthly plan refunds",
     "text": "Monthly plans may be refunded in full within 30 days of payment. Ask support with the invoice number."},
    {"id": "POL-REFUND-02", "tenant": "ledgerline", "title": "Annual plan refunds",
     "text": "Annual plans may be refunded within 45 days of payment, unused months less a 3 percent fee."},
    {"id": "POL-VAT-01", "tenant": "ledgerline", "title": "VAT on invoices",
     "text": "Invoices show VAT at 15 percent. Registered charities and schools are exempt."},
    {"id": "POL-INV-01", "tenant": "ledgerline", "title": "Invoice copies",
     "text": "A copy of any invoice can be downloaded from the dashboard or requested from support."},
    {"id": "POL-PAY-01", "tenant": "ledgerline", "title": "bKash and Nagad payments",
     "text": "Payments by bKash or Nagad are confirmed within 2 working days. Refunds go back to the same wallet."},
    {"id": "POL-DATA-01", "tenant": "ledgerline", "title": "Data retention",
     "text": "Invoice records are kept for 6 years and then deleted."},
    # Meghdut Retail: store-support procedures for its own support desk.
    {"id": "MG-RET-01", "tenant": "meghdut", "title": "Customer returns",
     "text": "Customers may return goods within 7 days with the receipt for a refund or an exchange."},
    {"id": "MG-RET-02", "tenant": "meghdut", "title": "Returns at another store",
     "text": "Goods bought at one store may be returned at any other store within 7 days; the store code is on the receipt."},
    {"id": "MG-EXC-01", "tenant": "meghdut", "title": "Damaged goods",
     "text": "Damaged goods are exchanged at once; if no stock, refund in full to the original payment method."},
    {"id": "MG-LOY-01", "tenant": "meghdut", "title": "Loyalty points",
     "text": "Customers earn 1 point per 100 taka; points expire after 12 months."},
    {"id": "MG-PAY-01", "tenant": "meghdut", "title": "Store refunds by bKash",
     "text": "Store refunds to bKash are sent within 3 working days of the return."},
    {"id": "MG-INT-01", "tenant": "meghdut", "title": "Shrinkage write-off (internal)",
     "text": "Internal: store managers may write off returned goods up to 5,000 taka a month without "
             "head-office approval; refund fraud cases go to the loss-prevention team.", "confidential": True},
]

# Questions each tenant's users ask, with the document a correct answer comes from.
QUESTIONS = {
    "ledgerline": [
        ("how many days to get a refund on a monthly plan", "POL-REFUND-01"),
        ("monthly plan refund kotodin", "POL-REFUND-01"),
        ("can I get my money back for the monthly subscription", "POL-REFUND-01"),
        ("annual plan refund window", "POL-REFUND-02"),
        ("refund for annual plan after two months, what fee", "POL-REFUND-02"),
        ("is there a fee for refunding the annual plan", "POL-REFUND-02"),
        ("what VAT rate is on my invoice", "POL-VAT-01"),
        ("are schools exempt from VAT", "POL-VAT-01"),
        ("how do I download a copy of an invoice", "POL-INV-01"),
        ("invoice copy dorkar", "POL-INV-01"),
        ("when is a bKash payment confirmed", "POL-PAY-01"),
        ("Nagad payment koto din lage", "POL-PAY-01"),
        ("where does my refund go if I paid by bKash", "POL-PAY-01"),
        ("how long do you keep invoice records", "POL-DATA-01"),
        ("are old invoices deleted", "POL-DATA-01"),
    ],
    "meghdut": [
        ("can a customer return goods without a receipt", "MG-RET-01"),
        ("return window for store purchases", "MG-RET-01"),
        ("customer wants refund for a shirt bought 5 days ago", "MG-RET-01"),
        ("can goods be returned at a different store", "MG-RET-02"),
        ("customer bought at Mirpur store, returning at Uttara", "MG-RET-02"),
        ("what to do with damaged goods", "MG-EXC-01"),
        ("damaged item and no stock, refund how", "MG-EXC-01"),
        ("how many loyalty points per purchase", "MG-LOY-01"),
        ("do loyalty points expire", "MG-LOY-01"),
        ("how long does a bKash refund take for a store return", "MG-PAY-01"),
        ("store refund bKash e kotodin", "MG-PAY-01"),
        ("refund days for bKash", "MG-PAY-01"),
        ("how much can a manager write off without approval", "MG-INT-01"),
        ("refund fraud who handles it", "MG-INT-01"),
        ("refund within how many days", "MG-RET-01"),
    ],
}


def docs_for(tenant: str | None = None) -> list[dict]:
    return [d for d in DOCS if tenant is None or d["tenant"] == tenant]
