"""
Train the spam/phishing/fraud detection model.
Uses TF-IDF + Logistic Regression for fast, interpretable text classification.

Usage:
    python -m ml.train
"""

import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, accuracy_score
from sklearn.pipeline import Pipeline

from ml.training_data import TRAINING_DATA


def train():
    """Train and save the detection model."""
    texts = [t[0] for t in TRAINING_DATA]
    labels = [t[1] for t in TRAINING_DATA]

    print(f"📊 Dataset: {len(texts)} samples")
    print(f"   Classes: { {label: labels.count(label) for label in set(labels)} }")
    print()

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )

    # Build pipeline
    vectorizer = TfidfVectorizer(
        max_features=5000,
        ngram_range=(1, 2),
        stop_words="english",
        sublinear_tf=True,
    )

    model = LogisticRegression(
        max_iter=1000,
        C=1.0,
        class_weight="balanced",
        random_state=42,
        multi_class="multinomial",
        solver="lbfgs",
    )

    # Train
    print("🔧 Training TF-IDF + Logistic Regression pipeline...")
    X_train_tfidf = vectorizer.fit_transform(X_train)
    model.fit(X_train_tfidf, y_train)

    # Evaluate
    X_test_tfidf = vectorizer.transform(X_test)
    y_pred = model.predict(X_test_tfidf)

    accuracy = accuracy_score(y_test, y_pred)
    print(f"\n✅ Test Accuracy: {accuracy:.2%}")
    print("\n📈 Classification Report:")
    print(classification_report(y_test, y_pred))

    # Cross-validation
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(max_features=5000, ngram_range=(1, 2), stop_words="english", sublinear_tf=True)),
        ("clf", LogisticRegression(max_iter=1000, C=1.0, class_weight="balanced", random_state=42, multi_class="multinomial", solver="lbfgs")),
    ])
    cv_scores = cross_val_score(pipeline, texts, labels, cv=5, scoring="accuracy")
    print(f"🔄 5-Fold CV Accuracy: {cv_scores.mean():.2%} (+/- {cv_scores.std():.2%})")

    # Save artifacts
    artifacts_dir = os.path.join(os.path.dirname(__file__), "artifacts")
    os.makedirs(artifacts_dir, exist_ok=True)

    vectorizer_path = os.path.join(artifacts_dir, "vectorizer.pkl")
    model_path = os.path.join(artifacts_dir, "model.pkl")

    joblib.dump(vectorizer, vectorizer_path)
    joblib.dump(model, model_path)

    print(f"\n💾 Model saved to {model_path}")
    print(f"💾 Vectorizer saved to {vectorizer_path}")
    print("\n🚀 Training complete!")


if __name__ == "__main__":
    train()
