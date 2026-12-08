import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

SENSOR_COLUMNS = [
    "temperature_c",
    "pressure_psi",
    "vibration_mm_s",
    "speed_rpm",
    "power_kw",
]


def create_historical_training_data(rows=5000, seed=42):
    """
    Create illustrative historical sensor data with a binary label:
    1 = failure within the next 24 hours; 0 = no failure within 24 hours.

    This is synthetic training data for a college demonstration, not real
    factory history. The label is generated from a transparent risk rule.
    """
    rng = np.random.default_rng(seed)
    temperature = rng.uniform(35, 105, rows)
    pressure = rng.uniform(45, 120, rows)
    vibration = rng.uniform(0.3, 12, rows)
    speed = rng.uniform(900, 1900, rows)
    power = rng.uniform(25, 110, rows)

    risk_score = (
        0.035 * (temperature - 65)
        + 0.55 * (vibration - 2.0)
        + 0.012 * (100 - pressure)
        + 0.0007 * np.abs(speed - 1500)
        + 0.025 * (power - 60)
    )

    # Add a little noise so the model learns a pattern rather than a perfect rule.
    noisy_score = risk_score + rng.normal(0, 0.55, rows)
    labels = (noisy_score >= 4.0).astype(int)

    features = np.column_stack([temperature, pressure, vibration, speed, power])
    return features, labels


def train_model():
    features, labels = create_historical_training_data()
    x_train, x_test, y_train, y_test = train_test_split(
        features, labels, test_size=0.2, random_state=42, stratify=labels
    )
    classifier = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_leaf=3,
        class_weight="balanced",
        random_state=42,
        n_jobs=1,
    )
    classifier.fit(x_train, y_train)
    accuracy = accuracy_score(y_test, classifier.predict(x_test))
    return classifier, accuracy
