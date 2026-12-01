def assess_risk(findings):

    if any(
        finding["severity"] == "High"
        for finding in findings
    ):
        return "High"

    if any(
        finding["severity"] == "Medium"
        for finding in findings
    ):
        return "Medium"

    return "Low"
def determine_audit_status(findings):
    if not findings:
        return "PASSED"

    return "REVIEW REQUIRED"