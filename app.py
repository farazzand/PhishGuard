import os
from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session, redirect, url_for, jsonify
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from helpers import login_required, call_llm, ai_analysis
import joblib
import uuid  # For scan ID (optional)
from dotenv import load_dotenv
import openai

# Configure application
app = Flask(__name__)

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

db = SQL("sqlite:///users.db")

load_dotenv()  # reads .env into environment variables
#OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    #warn or log that API key is missing
    print("Warning: OPENAI_API_KEY not set. Advanced AI will be disabled.")

#openai.api_key = OPENAI_API_KEY

# AI config & limits
MAX_INPUT_CHARS = 2000          # truncate very long inputs
LLM_MODEL = "gpt-3.5-turbo"     # small/cheap-ish model; change if you want
LLM_MAX_TOKENS = 200            # max tokens
LLM_TEMPERATURE = 0.2           # higher accuracy, and lower creativity in response




@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response

@app.route('/')
def index():
    return redirect(url_for('home'))


# Home page. No login required. Logged users and non-logged users will get 99% same aesthetics.
@app.route('/home')
def home():
    if not session.get("user_id"):
        return render_template("home.html")  # for logged-out / not logged-in users
    if session.get("user_id"):
        return render_template("home_logged.html")  # for logged-in users


# Log in already registered users
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    # Handle login POST request
    username = request.form.get('username')
    password = request.form.get('password')

    if not username or not password:
        flash('Please enter both username and password', 'login_error')
        return render_template('login.html')
    # Query database for username
    rows = db.execute(
        "SELECT * FROM users WHERE username = ?", username
    )

    # Ensure username exists and password is correct
    if len(rows) != 1 or not check_password_hash(
        rows[0]["hash"], password
    ):
        flash("invalid username and/or password", 'login_error')
        return render_template('login.html')

    # Remember which user has logged in
    session["user_id"] = rows[0]["id"]
    return redirect("/home")

# Register new user with required verifications
@app.route('/register', methods=['POST'])
def register():
    username = request.form.get('username')
    email = request.form.get('email')
    password = request.form.get('password')
    confirm_password = request.form.get('confirm_password')

    # Validation
    if not all([username, email, password, confirm_password]):
        flash('Please fill in all fields', 'register_error')
        return render_template('login.html')

    if password != confirm_password:
        flash('Passwords do not match', 'register_error')
        return render_template('login.html')

    if db.execute("SELECT * FROM users WHERE username = ?", request.form.get("username")):
        flash('Username already exists', 'register_error')
        return render_template('login.html')

    hash = generate_password_hash(request.form.get("password"))

    db.execute(
        "INSERT INTO users (username, hash) VALUES(?, ?)",
        request.form.get("username"),
        hash,
    )

    flash('Registration successful! Please log in.', 'register_success')
    return render_template('login.html')


#User profile. Change password. Top up balance
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    username = db.execute("SELECT username FROM users WHERE id = ?", session.get("user_id"))
    cash = db.execute("SELECT cash FROM users WHERE id = ?", session.get("user_id"))
    if request.method == 'GET':
        return render_template('profile.html', username = username[0]["username"], cash = cash[0]["cash"])

    if request.method == 'POST':
        amount = request.form.get("amount")
        new_cash = float(cash[0]["cash"]) + float(amount)
        db.execute("UPDATE users SET cash = ? WHERE id = ?", float(new_cash), session.get("user_id"))
        flash('Top-up successful', 'topup_success')
        return render_template('profile.html', username = username[0]["username"], cash = new_cash)



# Change password
@app.route("/changepass", methods=["GET", "POST"])
@login_required
def changepass():
    if request.method == "GET":
        return render_template("change-password.html")

    elif request.method == "POST":
        username = request.form.get('username')
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        #verification
        if new_password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('change-password.html')

        oldhash = db.execute("SELECT hash FROM users WHERE id = ?", session.get("user_id"))

        oldhash1 = oldhash[0]["hash"]
        print(check_password_hash(oldhash1, current_password))

        if not check_password_hash(oldhash1, current_password):
            flash('Current password is not correct', 'error')
            return render_template('change-password.html')
        if check_password_hash(oldhash1, new_password):
            flash('New password can not be the same as old password', 'error')
            return render_template('change-password.html')


        if request.form.get("new_password"):
            newhash = generate_password_hash(request.form.get("new_password"))
            db.execute(
                "UPDATE users SET hash = ? WHERE id = ?",
                newhash,
                session.get("user_id")
            )

    return redirect("/home")


@app.route("/logout")
def logout():
    """Log user out"""
    # Forget any user_id
    session.clear()
    return redirect("/home")


@app.route('/scan', methods=["GET", "POST"])
@login_required
def scan():
    user_cash = db.execute("SELECT cash FROM users WHERE id = ?", session.get("user_id"))
    cash = float(user_cash[0]["cash"])
    if request.method == "GET":
        return render_template('scan.html', cash=cash)


@app.route('/result', methods=["POST"])
@login_required
def result():
    scan_type = request.form.get("scan_type")  # user chooses 'local' or 'ai'
    user_message = request.form["text_content"]

    if scan_type == "local":
        # existing local ML code
        model = joblib.load("spam_detector_model.pkl")
        prediction = model.predict([user_message])[0]
        proba = model.predict_proba([user_message])[0]
        confidence = round(max(proba) * 100)
        uid = session.get("user_id")
        risk = "High" if confidence >= 80 else "Medium" if confidence >= 50 else "Low"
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
            "scan_type": "local"
        }

    elif scan_type == "ai":
        #OpenRoute AI API
        user_cash = db.execute("SELECT cash FROM users WHERE id = ?", session.get("user_id"))
        cash = float(user_cash[0]["cash"]) - 0.5
        uid = session.get("user_id")
        db.execute("UPDATE users SET cash = ? WHERE id = ?", cash, uid)
        ai_result = ai_analysis(user_message)
        scan_result = {
            "id": str(uuid.uuid4()),
            "original_text": user_message,
            "ai_analysis": ai_result,
            "scan_type": "ai"
        }

    return render_template('result.html', scan_result=scan_result)


@app.route("/explain", methods=["POST"])
@login_required
def explain():
    # Accept JSON or form
    payload = request.get_json(silent=True) or request.form
    text = (payload.get("text") or payload.get("text_content") or "").strip()
    if not text:
        return jsonify({"error": "No text provided."}), 400

    # 1) Truncate to control tokens
    if len(text) > MAX_INPUT_CHARS:
        text = text[:MAX_INPUT_CHARS] + "..."

    uid = session.get("user_id")

    if uid is None:
        return jsonify({"error": "not_logged_in"}), 401

    explanation = call_llm(text)
    return jsonify({"explanation": explanation}), 200
