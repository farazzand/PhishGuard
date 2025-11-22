# PhishGuard
#### Video Demo:  <(https://youtu.be/YQYp_q2ceEo)>

#### Description:

PhishGuard is a web application designed to help users detect phishing and spam messages quickly and efficiently. Users can copy and paste suspicious texts—such as emails, SMS messages, or other content—and scan them to determine whether they are safe or potentially harmful.

The application offers two scanning modes:
- A **free local machine learning model** scan, which provides a fast but lower-accuracy result based on a small dataset.
- An **advanced AI-powered scan** using the OpenRouter API, which delivers a more detailed and accurate analysis at a simulated cost of $0.50 per scan.

PhishGuard is built for educational purposes and simulates payment processes; no real transactions occur.

---

## Features

- **User Authentication and Profiles**:
  Users can register, log in, and manage their profiles securely. Each user receives a default balance of $10 to use for advanced AI scans. Passwords are hashed and stored securely in a SQLite database.

- **Two Scan Options**:
  1. **Local ML Model Scan**: Uses a simple, locally trained machine learning model based on a Kaggle spam dataset. It offers quick and free scanning with basic confidence scoring and keyword detection.
  2. **Advanced AI Scan**: Connects to the OpenRouter API to perform in-depth analysis and explanation of suspicious messages, deducting $0.50 from the user’s balance per scan.

- **Balance Management**:
  Users can view their current balance, simulate topping up funds via fake payment methods, and monitor spending on AI scans.

- **Result Presentation**:
  Scan results clearly show whether the text is classified as spam or safe, include confidence levels, risk ratings, and detected suspicious keywords or detailed AI explanations.

---

## How It Works

1. **Access** the homepage for an introduction and instructions.
2. **Register** or log in to create an account and receive a starting balance.
3. **Navigate** to the scan page, paste suspicious text, and select a scan type.
4. **View** the scan results with clear classification and explanations.
5. **Manage** your profile to top up balance or change your password as needed.

---

## Technical Details

- Backend: Python with Flask framework.
- Frontend: HTML and CSS designed with Mobirise.
- Database: SQLite3 storing user credentials, hashed passwords, and balances.
- Machine Learning: Local spam detection model trained using scikit-learn on Kaggle data.
- AI Integration: OpenRouter API using GPT-4o-mini model for advanced scans.
- Security: Password hashing via `werkzeug.security`; session management with Flask-Session.
- Dependencies: cs50 library for SQL, joblib for model loading, dotenv for environment variables.

---

## Limitations and Disclaimer

PhishGuard is an educational project and not intended for commercial or real-world security use. The AI scan cost and payment methods are simulated for demonstration only. The local ML model’s accuracy is limited by the dataset size. Users should rely on official security tools and best practices for phishing protection.

---

## Acknowledgments

- Harvard CS50x course for foundational knowledge.
- Kaggle for the spam dataset used in training the local model.
- OpenRouter for providing AI API access.
- ChatGPT and Claude for coding assistance.
- Mobirise for frontend design support.

---


