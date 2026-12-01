import sys

from pathlib import Path
from datetime import date, timedelta

import numpy as np
import pandas as pd

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from config import (
    HISTORICAL_DATA_PATH,
    RANDOM_STATE
)


VENDOR_PROFILES = {
    "TechNova Solutions": {
        "mean_total": 6500,
        "std_total": 1200,
        "mean_items": 3
    },
    "Digital Systems Ltd": {
        "mean_total": 1800,
        "std_total": 400,
        "mean_items": 2
    },
    "Global Office Supplies": {
        "mean_total": 1200,
        "std_total": 300,
        "mean_items": 5
    },
    "Apex Technology": {
        "mean_total": 4500,
        "std_total": 900,
        "mean_items": 3
    }
}


def generate_historical_data():

    rng = np.random.default_rng(
        RANDOM_STATE
    )

    records = []

    invoice_number = 1

    for vendor, profile in VENDOR_PROFILES.items():

        for _ in range(250):

            subtotal = max(
                100,
                rng.normal(
                    profile["mean_total"] / 1.10,
                    profile["std_total"] / 1.10
                )
            )

            subtotal = round(
                float(subtotal),
                2
            )

            discount = 0.0

            tax_rate = 10.0

            tax_amount = round(
                subtotal * tax_rate / 100,
                2
            )

            total = round(
                subtotal + tax_amount,
                2
            )

            item_count = max(
                1,
                int(
                    rng.poisson(
                        profile["mean_items"]
                    )
                )
            )

            invoice_date = (
                date(2026, 1, 1)
                + timedelta(
                    days=int(
                        rng.integers(0, 300)
                    )
                )
            )

            records.append({
                "invoice_id": (
                    f"HIST-{invoice_number:05d}"
                ),
                "vendor": vendor,
                "invoice_date": (
                    invoice_date.isoformat()
                ),
                "currency": "USD",
                "subtotal": subtotal,
                "discount": discount,
                "tax_rate": tax_rate,
                "tax_amount": tax_amount,
                "total": total,
                "item_count": item_count
            })

            invoice_number += 1

    dataframe = pd.DataFrame(records)

    dataframe.to_csv(
        HISTORICAL_DATA_PATH,
        index=False
    )

    print(
        f"Generated {len(dataframe)} "
        "historical invoices."
    )

    print("\nVendor distribution:")

    print(
        dataframe["vendor"].value_counts()
    )

    print("\nHistorical amount statistics:")

    print(
        dataframe.groupby("vendor")["total"]
        .agg(["mean", "median", "std"])
        .round(2)
    )

    print(
        f"\nSaved to: {HISTORICAL_DATA_PATH}"
    )


if __name__ == "__main__":
    generate_historical_data()