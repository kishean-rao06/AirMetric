from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
import secrets

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", secrets.token_hex(32))

USER_FILE = os.path.join(os.path.dirname(__file__), "users.txt")


def load_users():
    if not os.path.exists(USER_FILE):
        return {}

    with open(USER_FILE, "r", encoding="utf-8") as file:
        content = file.read().strip()
        return json.loads(content) if content else {}


def save_users(users):
    with open(USER_FILE, "w", encoding="utf-8") as file:
        json.dump(users, file, indent=4)


@app.route("/")
def home():
    if "username" not in session:
        return redirect("/login")

    return render_template("index.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        users = load_users()

        if not username or len(password) < 8:
            return "Enter a username and a password of at least 8 characters."

        if username in users:
            return "Username already exists."

        users[username] = generate_password_hash(password)
        save_users(users)

        return redirect("/login")

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        users = load_users()

        if username in users and check_password_hash(users[username], password):
            session.clear()
            session["username"] = username
            return redirect("/")

        return "Incorrect username or password."

    return render_template("login.html")


@app.route("/history")
def history():
    if "username" not in session:
        return redirect("/login")

    return render_template("history.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)