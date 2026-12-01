import sys

from pathlib import Path

import joblib
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.model_selection import train_test_split

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1])
)

from config import (
    HISTORICAL_DATA_PATH,
    ANOMALY_MODEL_PATH,
    ANOMALY_CONTAMINATION,
    RANDOM_STATE
)

from services.feature_engineering import (
    FEATURE_COLUMNS,
    build_vendor_profiles,
    build_feature_dataframe
)


def train_model():

    dataframe = pd.read_csv(
        HISTORICAL_DATA_PATH
    )

    train_data, test_data = train_test_split(
        dataframe,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=dataframe["vendor"]
    )

    vendor_profiles = build_vendor_profiles(
        train_data
    )

    X_train = build_feature_dataframe(
        train_data.to_dict("records"),
        vendor_profiles
    )

    X_test = build_feature_dataframe(
        test_data.to_dict("records"),
        vendor_profiles
    )

    model = IsolationForest(
        n_estimators=200,
        contamination=ANOMALY_CONTAMINATION,
        random_state=RANDOM_STATE,
        n_jobs=-1
    )

    model.fit(X_train)

    predictions = model.predict(X_test)

    anomaly_count = int(
        (predictions == -1).sum()
    )

    artifact = {
        "model": model,
        "vendor_profiles": vendor_profiles,
        "feature_columns": FEATURE_COLUMNS,
        "model_version": "1.0",
        "training_rows": len(X_train),
        "currency": "USD"
    }

    joblib.dump(
        artifact,
        ANOMALY_MODEL_PATH
    )

    print("Isolation Forest training completed.")

    print(
        f"Training records: {len(X_train)}"
    )

    print(
        f"Holdout records: {len(X_test)}"
    )

    print(
        f"Holdout anomalies: {anomaly_count}"
    )

    print(
        f"Holdout anomaly rate: "
        f"{anomaly_count / len(X_test):.2%}"
    )

    print("\nVendor historical medians:")

    for vendor, median in vendor_profiles.items():

        print(
            f"{vendor}: ${median:.2f}"
        )

    print(
        f"\nModel saved to: {ANOMALY_MODEL_PATH}"
    )


if __name__ == "__main__":
    train_model()