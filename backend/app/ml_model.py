"""
Machine learning layer for the wellness/burnout-risk analyzer.

For a real deployment you would replace `_generate_synthetic_training_data`
with a load of your actual historical dataset (CSV, warehouse table, etc.).
The pipeline itself (train once at startup, persist with joblib, expose a
`predict()` function used by the API layer) is what matters here and is
production-shaped: swap the data source and everything downstream is
unchanged.
"""

import os
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

FEATURE_NAMES = [
    "hours_worked",
    "sleep_hours",
    "stress_level",
    "exercise_freq",
    "tasks_completed",
]

MODEL_DIR = os.path.join(os.path.dirname(__file__), "trained_models")
os.makedirs(MODEL_DIR, exist_ok=True)

REGRESSOR_PATH = os.path.join(MODEL_DIR, "burnout_regressor.joblib")
CLUSTER_PATH = os.path.join(MODEL_DIR, "kmeans.joblib")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.joblib")

CLUSTER_LABELS = {
    0: "Balanced",
    1: "Overworked",
    2: "Sedentary / Under-recovered",
}


def _generate_synthetic_training_data(n=4000, seed=42):
    """Synthetic-but-plausible training data with a hand-crafted ground-truth
    burnout formula plus noise, standing in for a real labeled dataset."""
    rng = np.random.default_rng(seed)
    hours_worked = rng.normal(8.5, 2.2, n).clip(2, 16)
    sleep_hours = rng.normal(6.7, 1.4, n).clip(2, 10)
    stress_level = rng.normal(5.5, 2.0, n).clip(1, 10)
    exercise_freq = rng.poisson(2.2, n).clip(0, 10)
    tasks_completed = rng.normal(12, 5, n).clip(0, 40)

    # Ground-truth risk formula (hidden from the model; it must learn it).
    risk = (
        (hours_worked - 7) * 4.5
        + (7 - sleep_hours) * 5.0
        + stress_level * 6.0
        - exercise_freq * 3.0
        + (tasks_completed - 12) * 0.4
        + rng.normal(0, 6, n)
    )
    risk = np.clip(risk + 40, 0, 100)

    df = pd.DataFrame(
        {
            "hours_worked": hours_worked,
            "sleep_hours": sleep_hours,
            "stress_level": stress_level,
            "exercise_freq": exercise_freq,
            "tasks_completed": tasks_completed,
            "burnout_risk_score": risk,
        }
    )
    return df


def train_and_persist_models():
    df = _generate_synthetic_training_data()
    X = df[FEATURE_NAMES].values
    y = df["burnout_risk_score"].values

    regressor = RandomForestRegressor(
        n_estimators=200, max_depth=8, random_state=42, n_jobs=-1
    )
    regressor.fit(X, y)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    kmeans.fit(X_scaled)

    joblib.dump(regressor, REGRESSOR_PATH)
    joblib.dump(kmeans, CLUSTER_PATH)
    joblib.dump(scaler, SCALER_PATH)
    return regressor, kmeans, scaler


def load_or_train_models():
    if all(os.path.exists(p) for p in (REGRESSOR_PATH, CLUSTER_PATH, SCALER_PATH)):
        regressor = joblib.load(REGRESSOR_PATH)
        kmeans = joblib.load(CLUSTER_PATH)
        scaler = joblib.load(SCALER_PATH)
        return regressor, kmeans, scaler
    return train_and_persist_models()


# Loaded once at process startup and reused for every request.
_regressor, _kmeans, _scaler = load_or_train_models()


def predict(features: dict):
    """features: dict with keys matching FEATURE_NAMES.
    Returns (risk_score: float, cluster_id: int, cluster_label: str, feature_importance: dict)
    """
    x = np.array([[features[name] for name in FEATURE_NAMES]])

    risk_score = float(_regressor.predict(x)[0])
    risk_score = round(max(0.0, min(100.0, risk_score)), 2)

    x_scaled = _scaler.transform(x)
    cluster_id = int(_kmeans.predict(x_scaled)[0])
    cluster_label = CLUSTER_LABELS.get(cluster_id, f"Cluster {cluster_id}")

    importances = _regressor.feature_importances_
    feature_importance = {
        name: round(float(imp), 4) for name, imp in zip(FEATURE_NAMES, importances)
    }

    return risk_score, cluster_id, cluster_label, feature_importance
