"""Grounded knowledge base documents and sample order records for the capstone help-desk."""
from dataclasses import dataclass


@dataclass(frozen=True)
class KBDoc:
    doc_id: str
    title: str
    text: str


KB_DOCS: list[KBDoc] = [
    KBDoc(
        doc_id="POL-101",
        title="Return and Refund Window",
        text="Customers may return unopened or defective items within 30 days for a full refund to the original payment method.",
    ),
    KBDoc(
        doc_id="POL-204",
        title="Damaged Item Replacement",
        text="If a laptop or hardware order arrives damaged or cracked, verify the order status and open a high-priority replacement ticket.",
    ),
    KBDoc(
        doc_id="POL-309",
        title="Order Status and Tracking Codes",
        text="Delivered orders include carrier proof of delivery. Missing packages marked delivered require a trace ticket within 7 days.",
    ),
    KBDoc(
        doc_id="POL-412",
        title="Billing and Duplicate Charge Escalation",
        text="Duplicate charges on the same invoice trigger a high-priority billing escalation ticket and an automatic refund review.",
    ),
    KBDoc(
        doc_id="POL-518",
        title="Hardware Warranty Coverage",
        text="All ProBook laptops carry a 12-month limited hardware warranty covering manufacturing defects.",
    ),
]

ORDERS: dict[str, dict] = {
    "ORD-8821": {
        "order_id": "ORD-8821",
        "customer": "Nadia Okafor",
        "item": "ProBook 14 Laptop",
        "amount_usd": 1299.00,
        "status": "delivered",
    },
    "ORD-9042": {
        "order_id": "ORD-9042",
        "customer": "David Chen",
        "item": "USB-C Dock Gen2",
        "amount_usd": 149.00,
        "status": "in_transit",
    },
    "ORD-9150": {
        "order_id": "ORD-9150",
        "customer": "Amina Bello",
        "item": "Studio Monitor 27",
        "amount_usd": 499.00,
        "status": "delivered",
    },
}
