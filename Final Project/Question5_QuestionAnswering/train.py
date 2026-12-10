from pathlib import Path
import json
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

BASE_DIR = Path(__file__).resolve().parent


# Load JSON data
def load_data(filename):
    with open(BASE_DIR / filename, encoding="utf-8") as file:
        return json.load(file)


# Train question recognition model
def train_model():
    training_data = load_data("training_data.json")

    questions = [row["question"] for row in training_data]
    intents = [row["intent"] for row in training_data]

    model = Pipeline([
        ("vectorizer", TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True
        )),
        ("classifier", LogisticRegression(
            max_iter=1000,
            C=10,
            random_state=42
        ))
    ])

    model.fit(questions, intents)

    joblib.dump(model, BASE_DIR / "intent_model.joblib")

    print("Question recognition model trained successfully.")
    print(f"Training examples: {len(questions)}")
    print(f"Question categories: {len(set(intents))}")


# Build document retrieval index
def train_retrieval():
    knowledge = load_data("knowledge_base.json")

    documents = [record["text"] for record in knowledge]

    vectorizer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        sublinear_tf=True
    )

    matrix = vectorizer.fit_transform(documents)

    joblib.dump({
        "vectorizer": vectorizer,
        "matrix": matrix,
        "knowledge": knowledge
    }, BASE_DIR / "retrieval_model.joblib")

    print("\nKnowledge retrieval index created successfully.")
    print(f"Knowledge records: {len(documents)}")


if __name__ == "__main__":
    print("TRAINING AI QUESTION ANSWERING SYSTEM")
    print("=" * 45)

    train_model()
    train_retrieval()

    print("\nTraining completed successfully.")
