"""Grounded policy documents and sample orders inherited from Capstone Part 1."""
from dataclasses import dataclass


@dataclass(frozen=True)
class KBDoc:
    doc_id: str
    title: str
    text: str


KB_DOCS: list[KBDoc] = [
    KBDoc("POL-101", "Return and Refund Window",
          "Customers may return unopened or defective items within 30 days for a full refund to the original payment method."),
    KBDoc("POL-204", "Damaged Item Replacement",
          "If a laptop or hardware order arrives damaged or cracked, verify the order status and open a high-priority replacement ticket."),
    KBDoc("POL-309", "Order Status and Tracking Codes",
          "Delivered orders include carrier proof of delivery. Missing packages marked delivered require a trace ticket within 7 days."),
    KBDoc("POL-412", "Billing and Duplicate Charge Escalation",
          "Duplicate charges on the same invoice trigger a high-priority billing escalation ticket and an automatic refund review."),
]

ORDERS: dict[str, dict] = {
    "ORD-8821": {
        "order_id": "ORD-8821",
        "customer": "Nadia Okafor",
        "email": "nadia.okafor@example.com",
        "item": "ProBook 14 Laptop",
        "amount_usd": 1299.00,
        "status": "delivered",
    },
    "ORD-9042": {
        "order_id": "ORD-9042",
        "customer": "David Chen",
        "email": "david.chen@example.com",
        "item": "USB-C Dock Gen2",
        "amount_usd": 149.00,
        "status": "in_transit",
    },
}
