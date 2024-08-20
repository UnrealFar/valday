
import flask
from flask import request, redirect, url_for, session, jsonify
import json
import os
import requests
import bleach
from dotenv import load_dotenv
from firebase_admin import credentials, firestore, initialize_app, auth

# Load environment variables from .env file
load_dotenv()

# Initialize Flask app
app = flask.Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY')


# Firebase setup
service_account_key_json = os.getenv('FIREBASE_SERVICE_ACCOUNT_KEY')
service_account_key = json.loads(service_account_key_json)
cred = credentials.Certificate(service_account_key)
initialize_app(cred)
db = firestore.client()

FIREBASE_WEB_API_KEY = os.getenv('FIREBASE_WEB_API_KEY')
SIGN_IN_URL = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_WEB_API_KEY}"

def sanitize_html(content):
    return bleach.clean(content, tags=['p', 'a', 'b', 'i', 'u', 'strong', 'em'], strip=True)

def validate_content_length(content):
    max_length = 1000
    if len(content) > max_length:
        return False
    return True

@app.after_request
def apply_csp(response):
    response.headers['Content-Security-Policy'] = "default-src 'self';"
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response


# Routes
@app.route("/")
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return flask.render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        try:
            # Create user with Firebase Authentication
            user = auth.create_user(
                email=email,
                password=password
            )

            # Store additional user info in Firestore
            user_data = {"email": email}
            db.collection('users').document(user.uid).set(user_data)

            # Store user ID and email in session
            session['user_id'] = user.uid
            session['user_email'] = email

            return redirect(url_for('dashboard'))
        except Exception as e:
            return jsonify({"error": str(e)})

    return flask.render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        try:
            # Verify user credentials with Firebase REST API
            payload = {
                "email": email,
                "password": password,
                "returnSecureToken": True
            }
            response = requests.post(SIGN_IN_URL, json=payload)
            data = response.json()

            if 'error' in data:
                return jsonify({"error": data['error']['message']})

            # Store user ID and email in session
            session['user_id'] = data['localId']
            session['user_email'] = email

            return redirect(url_for('dashboard'))
        except Exception as e:
            return jsonify({"error": str(e)})

    return flask.render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    pages = db.collection('pages').where('user', '==', user_id).stream()
    pages_list = []
    for page in pages:
        page_data = page.to_dict()
        page_data['id'] = page.id
        pages_list.append(page_data)

    return flask.render_template("dashboard.html", pages=pages_list)

@app.route("/create_page", methods=["GET", "POST"])
def create_page():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]
        if not validate_content_length(content):
            redirect("/dashboard")
        page_data = {
            "user": session['user_id'],
            "title": title,
            "content": content,
        }
        db.collection('pages').add(page_data)
        return redirect(url_for('dashboard'))

    return flask.render_template("create_page.html")

@app.route("/view/<page_id>")
def view_page(page_id):
    page_ref = db.collection('pages').document(page_id)
    page = page_ref.get()
    if page.exists:
        return flask.render_template("view_page.html", page=page.to_dict())
    return "Page not found", 404

@app.route("/logout")
def logout():
    session.pop('user_id', None)
    session.pop('user_email', None)
    return redirect(url_for('index'))

if __name__ == "__main__":
    app.run("0.0.0.0", port=8080)
