from decimal import Decimal
from importlib.metadata import distribution


def generate_summary(audit_results):

    total_invoices = len(audit_results)

    passed_invoices = sum(
        1
        for result in audit_results
        if result["status"] == "PASSED"
    )

    flagged_invoices = sum(
        1
        for result in audit_results
        if result["status"] == "REVIEW REQUIRED"
    )

    total_findings = sum(
        len(result["findings"])
        for result in audit_results
    )
    exposure = calculate_financial_exposure(audit_results)

    risk_distribution = calculate_risk_distribution(audit_results)

    return {
    "total_invoices": total_invoices,
    "passed_invoices": passed_invoices,
    "flagged_invoices": flagged_invoices,
    "total_findings": total_findings,
    "potential_overpayments": exposure["potential_overpayments"],
    "potential_underpayments": exposure["potential_underpayments"],
    "risk_distribution": risk_distribution
}
def calculate_financial_exposure(audit_results):

    potential_overpayments = Decimal("0.00")
    potential_underpayments = Decimal("0.00")

    for result in audit_results:

        for finding in result["findings"]:

            if finding["type"] == "TOTAL_MISMATCH":

                difference = finding["difference"]

                if difference > 0:
                    potential_overpayments += difference

                elif difference < 0:
                    potential_underpayments += abs(difference)

    return {
        "potential_overpayments": potential_overpayments,
        "potential_underpayments": potential_underpayments
    }
def calculate_risk_distribution(audit_results):
     distribution = {
        "High": 0,
        "Medium": 0,
        "Low": 0,
    }

     for result in audit_results:
        risk = result.get("risk_level")
        if risk in distribution:
            distribution[risk] += 1

     return distribution