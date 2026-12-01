from decimal import Decimal, ROUND_HALF_UP


def to_money(value):
    return Decimal(str(value)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )
def validate_line_items(invoice):
    findings = []

    for item in invoice["items"]:

        expected = calculate_item_amount(item)
        actual = to_money(item["amount"])

        if expected != actual:
            findings.append({
                "type": "LINE_ITEM_MISMATCH",
                "severity": "High",
                "description": f"{item['description']} amount is incorrect",
                "expected": expected,
                "actual": actual,
                "difference": actual - expected
            })

    return findings
def calculate_item_amount(item):
    quantity = Decimal(str(item["quantity"]))
    unit_price = Decimal(str(item["unit_price"]))

    return to_money(quantity * unit_price)
def calculate_subtotal(invoice):
    return to_money(
        sum(
            calculate_item_amount(item)
            for item in invoice["items"]
        )
    )
    
def calculate_taxable_amount(invoice):
    subtotal = calculate_subtotal(invoice)
    discount = to_money(invoice["discount"])

    return to_money(subtotal - discount)
def calculate_tax(invoice):
    taxable_amount = calculate_taxable_amount(invoice)
    tax_rate = Decimal(str(invoice["tax_rate"]))

    return to_money(
        taxable_amount * tax_rate / Decimal("100")
    )
    
def calculate_total(invoice):
    taxable_amount = calculate_taxable_amount(invoice)
    tax = calculate_tax(invoice)

    return to_money(taxable_amount + tax)

def validate_subtotal(invoice):
    findings = []

    expected = calculate_subtotal(invoice)
    actual = to_money(invoice["subtotal"])

    if expected != actual:
        findings.append({
            "type": "SUBTOTAL_MISMATCH",
            "severity": "High",
            "description": "Invoice subtotal is incorrect",
            "expected": expected,
            "actual": actual,
            "difference": actual - expected
        })

    return findings
def validate_tax(invoice):
    findings = []

    expected = calculate_tax(invoice)
    actual = to_money(invoice["tax_amount"])

    if expected != actual:
        findings.append({
            "type": "TAX_MISMATCH",
            "severity": "Medium",
            "description": "Invoice tax amount is incorrect",
            "expected": expected,
            "actual": actual,
            "difference": actual - expected,
        })

    return findings


def validate_total(invoice):
    findings = []

    expected = calculate_total(invoice)
    actual = to_money(invoice["total"])

    if expected != actual:
        findings.append({
            "type": "TOTAL_MISMATCH",
            "severity": "High",
            "description": "Invoice total is incorrect",
            "expected": expected,
            "actual": actual,
            "difference": actual - expected,
        })

    return findings
def audit_invoice(invoice):
    findings = []

    findings.extend(validate_line_items(invoice))
    findings.extend(validate_subtotal(invoice))
    findings.extend(validate_tax(invoice))
    findings.extend(validate_total(invoice))

    return findings