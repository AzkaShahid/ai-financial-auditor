from decimal import Decimal
import pytest

from services.financial_validator import (
    to_money,
    calculate_item_amount,
    calculate_subtotal,
    calculate_tax,
    calculate_total,
    audit_invoice
)
@pytest.fixture
def valid_invoice():
    return {
        "invoice_id": "TEST-001",
        "vendor": "Test Vendor",
        "currency": "USD",
        "items": [
            {
                "description": "Laptop",
                "quantity": 5,
                "unit_price": 800,
                "amount": 4000
            },
            {
                "description": "Monitor",
                "quantity": 10,
                "unit_price": 200,
                "amount": 2000
            }
        ],
        "subtotal": 6000,
        "discount": 0,
        "tax_rate": 10,
        "tax_amount": 600,
        "total": 6600
    }


def test_to_money_rounding():
    result = to_money("10.567")

    assert result == Decimal("10.57")
def test_calculate_item_amount():
    item = {
        "description": "Laptop",
        "quantity": 5,
        "unit_price": 800,
        "amount": 4000
    }

    result = calculate_item_amount(item)

    assert result == Decimal("4000.00")
    
def test_calculate_subtotal(valid_invoice):

    result = calculate_subtotal(valid_invoice)

    assert result == Decimal("6000.00")
def test_calculate_tax(valid_invoice):
    
    result = calculate_tax(valid_invoice)

    assert result == Decimal("600.00")


def test_calculate_total(valid_invoice):
    
    result = calculate_total(valid_invoice)

    assert result == Decimal("6600.00")
def test_valid_invoice_passes(valid_invoice):

    findings = audit_invoice(valid_invoice)

    assert findings == []
    
def test_incorrect_invoice_total(valid_invoice):

    valid_invoice["total"] = 7000

    findings = audit_invoice(valid_invoice)

    assert len(findings) == 1

    assert findings[0]["type"] == "TOTAL_MISMATCH"

    assert findings[0]["severity"] == "High"

    assert findings[0]["expected"] == Decimal("6600.00")

    assert findings[0]["actual"] == Decimal("7000.00")

    assert findings[0]["difference"] == Decimal("400.00")
    
def test_incorrect_line_item(valid_invoice):

    valid_invoice["items"][0]["amount"] = 4500

    findings = audit_invoice(valid_invoice)
    
    assert len(findings) == 1
    assert findings[0]["type"] == "LINE_ITEM_MISMATCH"
    assert findings[0]["severity"] == "High"
    assert findings[0]["expected"] == Decimal("4000.00")
    assert findings[0]["actual"] == Decimal("4500.00")
    assert findings[0]["difference"] == Decimal("500.00")
    
def test_invoice_with_discount(valid_invoice):

    valid_invoice["discount"] = 500
    valid_invoice["tax_rate"] = 15
    valid_invoice["tax_amount"] = 825
    valid_invoice["total"] = 6325

    assert calculate_tax(valid_invoice) == Decimal("825.00")

    assert calculate_total(valid_invoice) == Decimal("6325.00")

    assert audit_invoice(valid_invoice) == []