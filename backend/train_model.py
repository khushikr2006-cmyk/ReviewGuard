"""
ReviewGuard - Multi-Model Machine Learning Training & Evaluation
Trains and compares Logistic Regression, Random Forest, and Support Vector Machine (SVM).
Calculates authentic evaluation metrics (Accuracy, Precision, Recall, F1, Confusion Matrix)
and serializes the best performing model pipeline.
"""

import os
import json
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "reviews.csv") if os.path.exists(os.path.join(BASE_DIR, "reviews.csv")) else "reviews.csv"
MODEL_DIR = os.path.join(BASE_DIR, "model")
METRICS_PATH = os.path.join(MODEL_DIR, "model_metrics.json")
MODEL_PATH = os.path.join(MODEL_DIR, "fake_review_model.pkl")

def train_and_compare_models():
    print("=" * 65)
    print("   ReviewGuard Machine Learning Training & Benchmark Lab")
    print("=" * 65)

    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"Dataset not found at {DATA_PATH}")

    data = pd.read_csv(DATA_PATH)
    data = data.dropna(subset=["review", "label"])

    X = data["review"].astype(str)
    y = data["label"].astype(str).str.lower().str.strip()

    print(f"[✓] Loaded {len(data)} balanced samples from {DATA_PATH}")
    print(f"    - Genuine: {(y == 'genuine').sum()} samples")
    print(f"    - Fake:    {(y == 'fake').sum()} samples")

    # Stratified Train/Test Split (75% train, 25% test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    models_config = {
        "Logistic Regression": Pipeline([
            ("tfidf", TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2), sublinear_tf=True)),
            ("classifier", LogisticRegression(max_iter=1000, C=1.5, random_state=42))
        ]),
        "Random Forest": Pipeline([
            ("tfidf", TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2), sublinear_tf=True)),
            ("classifier", RandomForestClassifier(n_estimators=100, random_state=42))
        ]),
        "Support Vector Machine": Pipeline([
            ("tfidf", TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2), sublinear_tf=True)),
            ("classifier", CalibratedClassifierCV(LinearSVC(C=1.0, random_state=42)))
        ])
    }

    results = {}
    best_model_name = None
    best_f1 = -1.0
    best_pipeline = None

    for name, pipeline in models_config.items():
        print(f"\n[+] Training {name}...")
        pipeline.fit(X_train, y_train)
        predictions = pipeline.predict(X_test)

        acc = float(accuracy_score(y_test, predictions))
        prec = float(precision_score(y_test, predictions, pos_label="fake", zero_division=0))
        rec = float(recall_score(y_test, predictions, pos_label="fake", zero_division=0))
        f1 = float(f1_score(y_test, predictions, pos_label="fake", zero_division=0))
        cm = confusion_matrix(y_test, predictions, labels=["fake", "genuine"]).tolist()

        print(f"    Accuracy:  {acc * 100:.2f}%")
        print(f"    Precision: {prec * 100:.2f}%")
        print(f"    Recall:    {rec * 100:.2f}%")
        print(f"    F1-Score:  {f1 * 100:.2f}%")

        results[name] = {
            "name": name,
            "accuracy": round(acc * 100, 2),
            "precision": round(prec * 100, 2),
            "recall": round(rec * 100, 2),
            "f1_score": round(f1 * 100, 2),
            "confusion_matrix": cm,
            "classes": ["Fake", "Genuine"],
            "dataset_samples": len(data),
            "test_samples": len(X_test)
        }

        if f1 > best_f1 or best_pipeline is None:
            best_f1 = f1
            best_model_name = name
            best_pipeline = pipeline

    # Save artifacts
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(best_pipeline, MODEL_PATH)

    summary = {
        "best_model": best_model_name,
        "models": results,
        "evaluated_at": pd.Timestamp.now().isoformat()
    }

    with open(METRICS_PATH, "w") as f:
        json.dump(summary, f, indent=2)

    print("\n" + "=" * 65)
    print(f"[✓] Best Model: {best_model_name} (Saved to {MODEL_PATH})")
    print(f"[✓] Model Metrics saved to: {METRICS_PATH}")
    print("=" * 65)

    return summary

if __name__ == "__main__":
    train_and_compare_models()
