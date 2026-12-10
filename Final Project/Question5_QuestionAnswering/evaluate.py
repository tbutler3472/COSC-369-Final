from pathlib import Path
import json
import joblib

from sklearn.metrics import accuracy_score, classification_report

BASE_DIR = Path(__file__).resolve().parent

# Load the trained model
model = joblib.load(BASE_DIR / "intent_model.joblib")

# Load the separate testing dataset
with open(BASE_DIR / "test_data.json", encoding="utf-8") as file:
    test_data = json.load(file)

questions = [item["question"] for item in test_data]
expected = [item["intent"] for item in test_data]

# Predict question categories
predictions = model.predict(questions)

print("QUESTION ANSWERING SYSTEM EVALUATION")
print("=" * 60)

# Display individual testing results
for question, actual, predicted in zip(
    questions, expected, predictions
):
    status = "PASS" if actual == predicted else "FAIL"

    print(f"\nQuestion: {question}")
    print(f"Expected: {actual}")
    print(f"Predicted: {predicted}")
    print(f"Result: {status}")

# Calculate overall accuracy
accuracy = accuracy_score(expected, predictions)

correct = sum(
    actual == predicted
    for actual, predicted in zip(expected, predictions)
)

print("\n" + "=" * 60)
print("TESTING SUMMARY")
print(f"Total test questions: {len(questions)}")
print(f"Correct predictions: {correct}")
print(f"Incorrect predictions: {len(questions) - correct}")
print(f"Testing accuracy: {accuracy * 100:.2f}%")

print("\nCLASSIFICATION REPORT")
print(classification_report(
    expected,
    predictions,
    zero_division=0
))
