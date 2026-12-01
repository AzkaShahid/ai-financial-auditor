import sys

from pathlib import Path
from decimal import Decimal

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from sqlalchemy import select

from database.connection import (
    initialize_database,
    SessionLocal
)

from database.models import (
    Vendor,
    PurchaseOrder,
    PurchaseOrderItem,
    GoodsReceipt
)

from services.vendor_service import normalize_name


def seed_database():

    initialize_database()

    with SessionLocal.begin() as session:

        vendor_names = [
            "TechNova Solutions",
            "Digital Systems Ltd",
            "Global Office Supplies",
            "Apex Technology"
        ]

        vendors = {}

        for name in vendor_names:

            vendor = session.scalar(
                select(Vendor).where(
                    Vendor.normalized_name
                    == normalize_name(name)
                )
            )

            if not vendor:

                vendor = Vendor(
                    name=name,
                    normalized_name=normalize_name(name),
                    is_active=True
                )

                session.add(vendor)
                session.flush()

            vendors[name] = vendor

        orders = [
            {
                "po_number": "PO-1001",
                "vendor": "TechNova Solutions",
                "items": [
                    ("Laptop", "5", "800", "5"),
                    ("Monitor", "10", "200", "10")
                ]
            },
            {
                "po_number": "PO-1002",
                "vendor": "Digital Systems Ltd",
                "items": [
                    ("Software License", "10", "150", "8")
                ]
            }
        ]

        for order in orders:

            existing = session.scalar(
                select(PurchaseOrder).where(
                    PurchaseOrder.po_number
                    == order["po_number"]
                )
            )

            if existing:
                continue

            purchase_order = PurchaseOrder(
                po_number=order["po_number"],
                vendor_id=vendors[order["vendor"]].id,
                currency="USD",
                status="OPEN"
            )

            session.add(purchase_order)
            session.flush()

            for index, item in enumerate(
                order["items"],
                start=1
            ):

                description, quantity, price, received = item

                po_item = PurchaseOrderItem(
                    purchase_order_id=purchase_order.id,
                    description=description,
                    quantity=Decimal(quantity),
                    unit_price=Decimal(price)
                )

                session.add(po_item)
                session.flush()

                receipt = GoodsReceipt(
                    po_item_id=po_item.id,
                    receipt_number=(
                        f"GR-{order['po_number']}-{index}"
                    ),
                    received_quantity=Decimal(received)
                )

                session.add(receipt)

    print("Database initialized successfully.")
    print("Sample enterprise data seeded.")


if __name__ == "__main__":
    seed_database()