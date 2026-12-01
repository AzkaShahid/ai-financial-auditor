from functools import lru_cache

import joblib
import pandas as pd

from config import ANOMALY_MODEL_PATH

from services.feature_engineering import (
    build_invoice_features
)


@lru_cache(maxsize=1)
def load_anomaly_model():

    if not ANOMALY_MODEL_PATH.exists():

        raise FileNotFoundError(
            "Train the anomaly model first."
        )

    return joblib.load(
        ANOMALY_MODEL_PATH
    )


def detect_anomaly(
    invoice,
    artifact=None
):

    if artifact is None:

        artifact = load_anomaly_model()

    model = artifact["model"]

    profiles = artifact["vendor_profiles"]

    try:

        features = build_invoice_features(
            invoice,
            profiles
        )

    except (
        ValueError,
        KeyError,
        TypeError
    ) as error:

        return {
            "status": "NOT_EVALUATED",
            "is_anomaly": None,
            "decision_score": None,
            "signals": [],
            "reason": str(error)
        }

    dataframe = pd.DataFrame(
        [features],
        columns=artifact["feature_columns"]
    )

    prediction = int(
        model.predict(dataframe)[0]
    )

    decision_score = float(
        model.decision_function(
            dataframe
        )[0]
    )

    signals = []

    ratio = features["vendor_amount_ratio"]

    if ratio >= 3:

        signals.append(
            f"Invoice amount is {ratio:.2f} times "
            "the historical vendor median."
        )

    elif ratio <= 0.25:

        signals.append(
            "Invoice amount is substantially "
            "below the historical vendor median."
        )

    return {
        "status": (
            "ANOMALY"
            if prediction == -1
            else "NORMAL"
        ),
        "is_anomaly": prediction == -1,
        "decision_score": round(
            decision_score,
            6
        ),
        "vendor_median": round(
            profiles[invoice["vendor"]],
            2
        ),
        "vendor_amount_ratio": round(
            ratio,
            4
        ),
        "features": features,
        "signals": signals,
        "model_version": artifact["model_version"]
    }