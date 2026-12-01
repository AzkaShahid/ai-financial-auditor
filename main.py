import json
from decimal import Decimal
from services.financial_validator import validate_line_items
from services.financial_validator import audit_invoice
from services.report_service import generate_summary
from services.financial_validator import (
    calculate_subtotal,
    calculate_taxable_amount,
    calculate_tax,
    calculate_total
)
from services.risk_engine import (
    assess_risk,
    determine_audit_status
)

def load_invoices(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            invoices = json.load(file, parse_float=Decimal)

        return invoices

    except FileNotFoundError:
        print("Invoice file not found.")
        return []

    except json.JSONDecodeError:
        print("Invalid JSON file.")
        return []


invoices = load_invoices("data/invoices.json")
audit_results = []

for invoice in invoices:

    findings = audit_invoice(invoice)

    risk_level = assess_risk(findings)
    status = determine_audit_status(findings)

    print(f"\nInvoice: {invoice['invoice_id']}")
    print(f"Vendor: {invoice['vendor']}")
    print(f"Risk Level: {risk_level}")
    print(f"Status: {status}")
    print(f"Total Findings: {len(findings)}")
    audit_result = {
    "invoice_id": invoice["invoice_id"],
    "vendor": invoice["vendor"],
    "currency": invoice["currency"],
    "risk_level": risk_level,
    "status": status,
    "findings": findings
}

    audit_results.append(audit_result)

    for finding in findings:
        print(f"\nFinding: {finding['type']}")
        print(f"Severity: {finding['severity']}")
        print(f"Description: {finding['description']}")
        print(f"Expected: ${finding['expected']}")
        print(f"Actual: ${finding['actual']}")
        print(f"Difference: ${finding['difference']}")
        summary = generate_summary(audit_results)

print("\n========== AUDIT SUMMARY ==========")

print(f"Total Invoices: {summary['total_invoices']}")
print(f"Passed Invoices: {summary['passed_invoices']}")
print(f"Flagged Invoices: {summary['flagged_invoices']}")
print(f"Total Findings: {summary['total_findings']}")

print(
    f"Potential Overpayments: "
    f"${summary['potential_overpayments']}"
)

print(
    f"Potential Underpayments: "
    f"${summary['potential_underpayments']}"
)

print("\nRisk Distribution:")

for risk, count in summary["risk_distribution"].items():
    print(f"{risk}: {count}")