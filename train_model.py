import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score
import joblib

# Load data
df = pd.read_csv("training_material/spam.csv", encoding="latin-1")[["v1", "v2"]]
df.columns = ["label", "text"]

# Convert labels to 0 (ham) and 1 (spam)
df["label"] = df["label"].map({"ham": 0, "spam": 1})

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(df["text"], df["label"], test_size=0.2, random_state=42)

# Create a pipeline: TF-IDF + Naive Bayes classifier
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("nb", MultinomialNB())
])

# Train the model
model.fit(X_train, y_train)

# Optional: test accuracy
y_pred = model.predict(X_test)
print("Accuracy:", accuracy_score(y_test, y_pred))

# Save model
joblib.dump(model, "spam_detector_model.pkl")
