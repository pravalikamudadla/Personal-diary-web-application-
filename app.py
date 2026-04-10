from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import date

app = Flask(__name__)
app.secret_key = "secret123"

# Database setup
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute('''CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )''')

    cur.execute('''CREATE TABLE IF NOT EXISTS entries(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT,
        content TEXT,
        mood TEXT,
        date TEXT
    )''')

    conn.commit()
    conn.close()

init_db()

# Login
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p))
        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = u
            return redirect("/dashboard")
        else:
            return "Invalid Login ❌"

    return render_template("login.html")

# Register
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO users (username,password) VALUES (?,?)",(u,p))
        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("register.html")

# Dashboard
@app.route("/dashboard")
def dashboard():
    user = session.get("user")

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM entries WHERE user=?", (user,))
    data = cur.fetchall()
    conn.close()

    return render_template("dashboard.html", data=data)

# Add Entry
@app.route("/add", methods=["GET","POST"])
def add():
    if request.method == "POST":
        content = request.form["content"]
        mood = request.form["mood"]
        today = str(date.today())
        user = session.get("user")

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO entries (user,content,mood,date) VALUES (?,?,?,?)",
                    (user,content,mood,today))
        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("add.html")

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)