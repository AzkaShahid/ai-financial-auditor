import json

from config import (
    BASE_DIR,
    INTELLIGENCE_DIR
)

from services.intelligence_service import (
    analyze_invoice_intelligence
)


RECONCILED_DIR = (
    BASE_DIR / "data" / "reconciled"
)


def main():

    files = sorted(
        RECONCILED_DIR.glob(
            "*_reconciled.json"
        )
    )

    if not files:

        print(
            "No reconciliation reports found."
        )

        return

    summary = {
        "analyzed": 0,
        "anomalies": 0,
        "policy_findings": 0,
        "review_required": 0,
        "skipped": 0,
        "failed": 0
    }

    for file_path in files:

        print("\n" + "=" * 60)

        print(
            f"Analyzing: {file_path.name}"
        )

        with open(
            file_path,
            encoding="utf-8"
        ) as file:

            reconciliation_results = json.load(
                file
            )

        intelligence_results = []

        for result in reconciliation_results:

            if (
                result["status"]
                == "ALREADY_PROCESSED"
            ):

                continue

            try:

                analysis = (
                    analyze_invoice_intelligence(
                        result
                    )
                )

                intelligence_results.append(
                    analysis
                )

                print(
                    "\nInvoice:",
                    analysis["invoice_id"]
                )

                if (
                    analysis["status"]
                    == "INTELLIGENCE_SKIPPED"
                ):

                    summary["skipped"] += 1

                    print(analysis["reason"])

                    continue

                summary["analyzed"] += 1

                anomaly = analysis[
                    "anomaly_detection"
                ]

                policy = analysis[
                    "policy_assessment"
                ]

                print(
                    "Anomaly status:",
                    anomaly["status"]
                )

                print(
                    "Anomaly score:",
                    anomaly["decision_score"]
                )

                print(
                    "Vendor amount ratio:",
                    anomaly.get(
                        "vendor_amount_ratio"
                    )
                )

                print(
                    "Policy status:",
                    policy["status"]
                )

                print("\nRetrieved policies:")

                for item in policy[
                    "retrieved_policies"
                ]:

                    print(
                        f"  {item['policy_id']} | "
                        f"{item['similarity']:.4f}"
                    )

                print("\nPolicy findings:")

                for finding in policy["findings"]:

                    print(
                        f"  {finding['policy_id']} | "
                        f"{finding['status']}"
                    )

                    print(
                        f"  {finding['explanation']}"
                    )

                    print(
                        f"  Action: "
                        f"{finding['recommended_action']}"
                    )

                for warning in policy["warnings"]:

                    print(
                        f"  Warning: {warning}"
                    )

                print(
                    "\nFinal status:",
                    analysis["status"]
                )

                if anomaly["is_anomaly"]:

                    summary["anomalies"] += 1

                summary["policy_findings"] += len(
                    policy["findings"]
                )

                if (
                    analysis["status"]
                    == "REVIEW_REQUIRED"
                ):

                    summary["review_required"] += 1

            except Exception as error:

                summary["failed"] += 1

                print(
                    f"Intelligence analysis failed: "
                    f"{error}"
                )

        output_path = (
            INTELLIGENCE_DIR
            / f"{file_path.stem}_intelligence.json"
        )

        with open(
            output_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                intelligence_results,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(
            f"\nSaved: {output_path.name}"
        )

    print(
        "\n========== INTELLIGENCE SUMMARY =========="
    )

    for key, value in summary.items():

        print(
            f"{key.replace('_', ' ').title()}: "
            f"{value}"
        )


if __name__ == "__main__":
    main()