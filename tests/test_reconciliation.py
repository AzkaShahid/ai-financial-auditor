from decimal import Decimal

import pytest

from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import Session

from database.connection import Base

from database.models import (
    Vendor,
    Invoice,
    PurchaseOrder,
    PurchaseOrderItem,
    GoodsReceipt,
    InvoiceOccurrence,
    AuditRecord
)

from services.vendor_service import (
    normalize_name,
    verify_vendor
)

from services.duplicate_service import (
    detect_duplicate,
    normalize_invoice_number
)

from services.matching_service import (
    three_way_match
)

from services.reconciliation_service import (
    reconcile_invoice
)


@pytest.fixture
def session():

    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    with Session(engine) as db:

        yield db

    engine.dispose()


@pytest.fixture
def vendor(session):

    vendor = Vendor(
        name="TechNova Solutions",
        normalized_name="technova solutions",
        is_active=True
    )

    session.add(vendor)
    session.flush()

    return vendor


@pytest.fixture
def invoice_data():

    return {
        "invoice_id": "INV-001",
        "vendor": "TechNova Solutions",
        "invoice_date": "2026-11-20",
        "currency": "USD",
        "items": [{
            "description": "Laptop",
            "quantity": "5",
            "unit_price": "800",
            "amount": "4000"
        }],
        "subtotal": "4000",
        "discount": "0",
        "tax_rate": "10",
        "tax_amount": "400",
        "total": "4400",
        "source_pages": [1]
    }


@pytest.fixture
def purchase_order(session, vendor):

    po = PurchaseOrder(
        po_number="PO-1001",
        vendor_id=vendor.id,
        currency="USD",
        status="OPEN"
    )

    session.add(po)
    session.flush()

    item = PurchaseOrderItem(
        purchase_order_id=po.id,
        description="Laptop",
        quantity=Decimal("5"),
        unit_price=Decimal("800")
    )

    session.add(item)
    session.flush()

    receipt = GoodsReceipt(
        po_item_id=item.id,
        receipt_number="GR-1001",
        received_quantity=Decimal("5")
    )

    session.add(receipt)
    session.flush()

    return po


def test_normalize_vendor():

    assert normalize_name(
        "  TECHNOVA   Solutions "
    ) == "technova solutions"


def test_exact_vendor_match(session, vendor):

    matched, findings = verify_vendor(
        session,
        "TECHNOVA SOLUTIONS"
    )

    assert matched.id == vendor.id
    assert findings == []


def test_unknown_vendor(session, vendor):

    matched, findings = verify_vendor(
        session,
        "Unknown Trading"
    )

    assert matched is None
    assert findings[0]["type"] == "UNKNOWN_VENDOR"


def test_fuzzy_vendor_match(session, vendor):

    matched, findings = verify_vendor(
        session,
        "TechNova Solution"
    )

    assert matched is None

    assert findings[0]["type"] == (
        "POSSIBLE_VENDOR_MATCH"
    )


def test_inactive_vendor(session, vendor):

    vendor.is_active = False
    session.flush()

    matched, findings = verify_vendor(
        session,
        vendor.name
    )

    assert findings[0]["type"] == "INACTIVE_VENDOR"


def test_normalize_invoice_number():

    assert normalize_invoice_number(
        "inv-001"
    ) == "INV001"


def test_exact_duplicate(
    session,
    vendor,
    invoice_data
):

    existing = Invoice(
        vendor_id=vendor.id,
        invoice_number="INV-001",
        normalized_invoice_number="INV001",
        currency="USD",
        total=Decimal("4400"),
        invoice_data=invoice_data,
        payment_status="UNPAID"
    )

    session.add(existing)
    session.flush()

    matched, findings = detect_duplicate(
        session,
        vendor.id,
        invoice_data
    )

    assert matched.id == existing.id

    assert findings[0]["type"] == (
        "DUPLICATE_INVOICE"
    )


def test_already_paid_invoice(
    session,
    vendor,
    invoice_data
):

    session.add(Invoice(
        vendor_id=vendor.id,
        invoice_number="INV-001",
        normalized_invoice_number="INV001",
        currency="USD",
        total=Decimal("4400"),
        invoice_data=invoice_data,
        payment_status="PAID"
    ))

    session.flush()

    _, findings = detect_duplicate(
        session,
        vendor.id,
        invoice_data
    )

    assert any(
        finding["type"] == "ALREADY_PAID_INVOICE"
        for finding in findings
    )


def test_possible_duplicate(
    session,
    vendor,
    invoice_data
):

    session.add(Invoice(
        vendor_id=vendor.id,
        invoice_number="INV-001",
        normalized_invoice_number="INV001",
        currency="USD",
        total=Decimal("4400"),
        invoice_data=invoice_data,
        payment_status="UNPAID"
    ))

    session.flush()

    invoice_data["invoice_id"] = "INV-0001"

    matched, findings = detect_duplicate(
        session,
        vendor.id,
        invoice_data
    )

    assert matched is None

    assert findings[0]["type"] == (
        "POSSIBLE_DUPLICATE"
    )


def test_successful_three_way_match(
    session,
    vendor,
    invoice_data,
    purchase_order
):

    findings = three_way_match(
        session,
        vendor.id,
        invoice_data,
        "PO-1001"
    )

    assert findings == []


def test_price_mismatch(
    session,
    vendor,
    invoice_data,
    purchase_order
):

    invoice_data["items"][0]["unit_price"] = "900"

    findings = three_way_match(
        session,
        vendor.id,
        invoice_data,
        "PO-1001"
    )

    assert any(
        finding["type"] == "PO_PRICE_MISMATCH"
        for finding in findings
    )


def test_received_quantity_mismatch(
    session,
    vendor,
    invoice_data,
    purchase_order
):

    receipt = session.scalar(
        select(GoodsReceipt)
    )

    receipt.received_quantity = Decimal("3")

    session.flush()

    findings = three_way_match(
        session,
        vendor.id,
        invoice_data,
        "PO-1001"
    )

    assert any(
        finding["type"]
        == "RECEIVED_QUANTITY_EXCEEDED"
        for finding in findings
    )


def test_missing_purchase_order(
    session,
    vendor,
    invoice_data
):

    findings = three_way_match(
        session,
        vendor.id,
        invoice_data,
        None
    )

    assert findings[0]["type"] == (
        "MISSING_PURCHASE_ORDER"
    )


def test_split_line_quantity(
    session,
    vendor,
    invoice_data,
    purchase_order
):

    invoice_data["items"] = [
        {
            "description": "Laptop",
            "quantity": "3",
            "unit_price": "800"
        },
        {
            "description": "Laptop",
            "quantity": "3",
            "unit_price": "800"
        }
    ]

    findings = three_way_match(
        session,
        vendor.id,
        invoice_data,
        "PO-1001"
    )

    assert any(
        finding["type"]
        == "ORDER_QUANTITY_EXCEEDED"
        for finding in findings
    )


def test_reconciliation_idempotency(
    session,
    vendor,
    invoice_data,
    purchase_order
):

    document = {
        "file_name": "invoice.pdf",
        "file_hash": "a" * 64
    }

    audit = {
        "invoice_id": "INV-001",
        "vendor": vendor.name,
        "currency": "USD",
        "source_pages": [1],
        "invoice_data": invoice_data,
        "findings": [],
        "extraction_warnings": [],
        "financial_validation_performed": True
    }

    first = reconcile_invoice(
        session,
        document,
        audit,
        1,
        "PO-1001"
    )

    second = reconcile_invoice(
        session,
        document,
        audit,
        1,
        "PO-1001"
    )

    assert first["status"] == "PASSED"

    assert second["status"] == "ALREADY_PROCESSED"

    assert session.scalar(
        select(func.count()).select_from(Invoice)
    ) == 1

    assert session.scalar(
        select(func.count()).select_from(
            InvoiceOccurrence
        )
    ) == 1

    assert session.scalar(
        select(func.count()).select_from(AuditRecord)
    ) == 1