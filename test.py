import os
from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session, redirect, url_for
from flask_session import Session
from flask import render_template
from werkzeug.security import check_password_hash, generate_password_hash
from helpers import apology, login_required, lookup, usd
import joblib
from datetime import datetime
import time
import uuid  # For scan ID (optional)


model = joblib.load("spam_detector_model.pkl")
prediction = None
user_message = ""
user_message = "URGENT! You have won a 1 week FREE membership in our å£100,000 Prize Jackpot! Txt the word: CLAIM to No: 81010 T&C www.dbuk.net LCCLTD POBOX 4403LDNW1A7RW18"


# Vectorize input
#user_vector = vectorizer.transform([user_message])

# Predict
prediction = model.predict([user_message])[0]
proba = model.predict_proba([user_message])[0]

confidence = round(max(proba) * 100)

if confidence >= 80:
    risk = "High"
elif confidence >= 50:
    risk = "Medium"
else:
    risk = "Low"

suspicious_keywords = ["login", "verify", "urgent", "click", "password", "account", "bank", "free", "update", "congratulations"]
detected_keywords = [kw for kw in suspicious_keywords if kw in user_message.lower()]

scan_result = {
    "id": str(uuid.uuid4()),
    "original_text": user_message,
    "is_spam": bool(prediction),
    "predicted_label": "Spam" if prediction == 1 else "Safe",
    "confidence": confidence,
    "probabilities": {
        "not_spam": round(proba[0] * 100, 2),
        "spam": round(proba[1] * 100, 2)
    },
    "risk_level": risk,
    "detected_keywords": detected_keywords,
    "scan_type": "local",
}
print (scan_result)
