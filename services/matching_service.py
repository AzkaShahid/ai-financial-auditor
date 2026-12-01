from decimal import Decimal

from sqlalchemy import select, func

from database.models import (
    PurchaseOrder,
    PurchaseOrderItem,
    GoodsReceipt
)

from services.vendor_service import normalize_name


def create_finding(
    finding_type,
    severity,
    description
):

    return {
        "type": finding_type,
        "severity": severity,
        "description": description
    }


def three_way_match(
    session,
    vendor_id,
    invoice_data,
    po_number
):

    findings = []

    if not po_number:

        return [create_finding(
            "MISSING_PURCHASE_ORDER",
            "High",
            "No confirmed purchase order reference."
        )]

    purchase_order = session.scalar(
        select(PurchaseOrder).where(
            PurchaseOrder.po_number == po_number
        )
    )

    if not purchase_order:

        return [create_finding(
            "PURCHASE_ORDER_NOT_FOUND",
            "High",
            f"Purchase order {po_number} not found."
        )]

    if purchase_order.vendor_id != vendor_id:

        return [create_finding(
            "PO_VENDOR_MISMATCH",
            "High",
            "Invoice vendor does not match PO vendor."
        )]

    if (
        purchase_order.currency
        != invoice_data["currency"]
    ):

        return [create_finding(
            "PO_CURRENCY_MISMATCH",
            "High",
            "Invoice currency does not match PO currency."
        )]

    if purchase_order.status != "OPEN":

        findings.append(create_finding(
            "PO_NOT_OPEN",
            "High",
            f"PO status is {purchase_order.status}."
        ))

    po_items = session.scalars(
        select(PurchaseOrderItem).where(
            PurchaseOrderItem.purchase_order_id
            == purchase_order.id
        )
    ).all()

    billed_quantities = {}

    for item in invoice_data["items"]:

        description = normalize_name(
            item["description"]
        )

        matching_items = [
            po_item
            for po_item in po_items
            if normalize_name(po_item.description)
            == description
        ]

        if len(matching_items) != 1:

            findings.append(create_finding(
                "PO_ITEM_MATCH_FAILED",
                "High",
                f"Cannot uniquely match "
                f"{item['description']} to a PO item."
            ))

            continue

        po_item = matching_items[0]

        invoice_quantity = Decimal(
            str(item["quantity"])
        )

        invoice_price = Decimal(
            str(item["unit_price"])
        )

        if invoice_quantity <= 0 or invoice_price < 0:

            findings.append(create_finding(
                "INVALID_ITEM_VALUES",
                "High",
                "Invalid invoice quantity or price."
            ))

            continue

        billed_quantities[po_item.id] = (
            billed_quantities.get(
                po_item.id,
                Decimal("0")
            )
            + invoice_quantity
        )

        if invoice_price != po_item.unit_price:

            findings.append({
                "type": "PO_PRICE_MISMATCH",
                "severity": "High",
                "description": (
                    f"Price mismatch for "
                    f"{item['description']}."
                ),
                "expected": str(po_item.unit_price),
                "actual": str(invoice_price),
                "difference": str(
                    invoice_price - po_item.unit_price
                )
            })

    for po_item in po_items:

        if po_item.id not in billed_quantities:
            continue

        billed = billed_quantities[po_item.id]

        received = session.scalar(
            select(
                func.sum(
                    GoodsReceipt.received_quantity
                )
            ).where(
                GoodsReceipt.po_item_id == po_item.id
            )
        )

        received = (
            received
            if received is not None
            else Decimal("0")
        )

        if billed > po_item.quantity:

            findings.append({
                "type": "ORDER_QUANTITY_EXCEEDED",
                "severity": "High",
                "description": (
                    f"Billed quantity exceeds ordered "
                    f"quantity for {po_item.description}."
                ),
                "expected": str(po_item.quantity),
                "actual": str(billed),
                "difference": str(
                    billed - po_item.quantity
                )
            })

        if billed > received:

            findings.append({
                "type": "RECEIVED_QUANTITY_EXCEEDED",
                "severity": "High",
                "description": (
                    f"Billed quantity exceeds received "
                    f"quantity for {po_item.description}."
                ),
                "expected": str(received),
                "actual": str(billed),
                "difference": str(
                    billed - received
                )
            })

    return findings