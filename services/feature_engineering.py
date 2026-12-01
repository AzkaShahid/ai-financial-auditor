import math

import pandas as pd


FEATURE_COLUMNS = [
    "log_total",
    "vendor_amount_ratio",
    "item_count",
    "average_line_value",
    "tax_rate"
]


def build_vendor_profiles(dataframe):

    profiles = (
        dataframe.groupby("vendor")["total"]
        .median()
        .to_dict()
    )

    return {
        vendor: float(median)
        for vendor, median in profiles.items()
    }


def build_invoice_features(
    invoice,
    vendor_profiles
):

    vendor = invoice["vendor"]

    if vendor not in vendor_profiles:

        raise ValueError(
            f"No historical profile for {vendor}."
        )

    if invoice["currency"] != "USD":

        raise ValueError(
            "Anomaly model supports USD only."
        )

    total = float(invoice["total"])

    subtotal = float(invoice["subtotal"])

    tax_rate = float(invoice["tax_rate"])

    if "items" in invoice:

        item_count = len(invoice["items"])

    else:

        item_count = int(invoice["item_count"])

    vendor_median = vendor_profiles[vendor]

    values = [
        total,
        subtotal,
        tax_rate,
        vendor_median
    ]

    if not all(
        math.isfinite(value)
        for value in values
    ):

        raise ValueError(
            "Non-finite financial values."
        )

    if (
        total < 0
        or subtotal < 0
        or item_count <= 0
        or vendor_median <= 0
    ):

        raise ValueError(
            "Invalid anomaly detection features."
        )

    return {
        "log_total": math.log1p(total),

        "vendor_amount_ratio": (
            total / vendor_median
        ),

        "item_count": item_count,

        "average_line_value": math.log1p(
            subtotal / item_count
        ),

        "tax_rate": tax_rate
    }


def build_feature_dataframe(
    invoices,
    vendor_profiles
):

    records = [
        build_invoice_features(
            invoice,
            vendor_profiles
        )
        for invoice in invoices
    ]

    return pd.DataFrame(
        records,
        columns=FEATURE_COLUMNS
    )