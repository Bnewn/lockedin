from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session, jsonify
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime, timezone

from helpers import apology, login_required

# Configure application
app = Flask(__name__)

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///lockedin.db")

# Create database tables if they do not exist
db.execute(
    """CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    hash TEXT NOT NULL,
    work_duration INTEGER DEFAULT 25,
    short_break INTEGER DEFAULT 5,
    long_break INTEGER DEFAULT 15,
    sessions_until_long_break INTEGER DEFAULT 4,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
"""
)

db.execute(
    """CREATE TABLE IF NOT EXISTS tasks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    completed INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
    )
"""
)

db.execute(
    """CREATE TABLE IF NOT EXISTS sessions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    task_id INTEGER,
    duration INTEGER NOT NULL,
    session_type TEXT DEFAULT 'work',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
    FOREIGN KEY (task_id) REFERENCES tasks(id)
    )
"""
)


@app.after_request
def after_request(response):
    # Ensure responses aren't cached
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    # Show dashboard with tasks
    tasks = db.execute(
        "SELECT * FROM tasks WHERE user_id = ? ORDER BY completed ASC, created_at DESC",
        session["user_id"],
    )

    total_sessions = db.execute(
        "SELECT COUNT(*) as count FROM sessions WHERE user_id = ? AND session_type = 'work'",
        session["user_id"],
    )[0]["count"]

    today_sessions = db.execute(
        "SELECT COUNT(*) as count FROM sessions WHERE user_id = ? AND session_type = 'work' AND DATE(created_at) = DATE('now')",
        session["user_id"],
    )[0]["count"]

    return render_template(
        "index.html",
        tasks=tasks,
        total_sessions=total_sessions,
        today_sessions=today_sessions,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    # logs user in
    session.clear()

    if request.method == "POST":

        username = (request.form.get("username")).strip()
        password = request.form.get("password")

        if not username:
            return apology("Must provide username", 403)

        if not password:
            return apology("Must provide password", 403)

        # searches database for user
        rows = db.execute("SELECT * FROM users where username = ?", username)

        # incorrect password
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], password):
            return apology("invalid username and/or password", 403)

        # user who is logged in for session
        session["user_id"] = rows[0]["id"]
        session["username"] = rows[0]["username"]

        flash("Logged in successfully!")
        return redirect("/")

    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    # logs the user out
    session.clear()
    return redirect("/")


@app.route("/register", methods=["GET", "POST"])
def register():
    # allow users to register for an account

    session.clear()

    if request.method == "POST":

        # define variables
        username = (request.form.get("username")).strip()
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        # conditionals for registering
        if not username:
            return apology("Must provide username", 400)
        if not password:
            return apology("Must provide password", 400)
        if not confirmation:
            return apology("Must provide password confirmation", 400)
        if confirmation != password:
            return apology("Passwords do not match", 400)

        hash = generate_password_hash(password)

        try:
            result = db.execute(
                """
                INSERT INTO users (username, hash, work_duration, short_break, long_break, sessions_until_long_break)
                VALUES (?, ?, 25, 5, 15, 4)
            """,
                username,
                hash,
            )

            session["user_id"] = result
            session["username"] = username
            flash("Registered successfully!")
            return redirect("/")
        except:
            return apology("username already exists", 400)

    else:
        return render_template("register.html")


@app.route("/change_password", methods=["GET", "POST"])
@login_required
def change_password():
    # allow users to change password for their account
    if request.method == "POST":

        # define variables
        current_password = request.form.get("current_password")
        new_password = request.form.get("new_password")
        confirmation = request.form.get("confirmation")

        # conditionals for registering
        if not current_password:
            return apology("Must provide current password", 400)
        if not new_password:
            return apology("Must provide new password", 400)
        if not confirmation:
            return apology("Must provide password confirmation", 400)
        if confirmation != new_password:
            return apology("Passwords do not match", 400)
        if current_password == new_password:
            return apology("New password cannot be the same as current password", 400)

        rows = db.execute(
            "SELECT hash FROM users WHERE id = :user_id", user_id=session["user_id"]
        )

        if not check_password_hash(rows[0]["hash"], current_password):
            return apology("current password is incorrect")

        new_hash = generate_password_hash(new_password)

        db.execute(
            "UPDATE users SET hash = :new_hash WHERE id = :user_id",
            new_hash=new_hash,
            user_id=session["user_id"],
        )
        flash("Password changed successfully!")
        return redirect("/")

    else:
        return render_template("change_password.html")


@app.route("/add_task", methods=["POST"])
@login_required
def add_task():
    # add task
    title = request.form.get("title")

    if not title:
        return apology("Must provide task title")

    db.execute(
        "INSERT INTO tasks (user_id, title) VALUES (?, ?)", session["user_id"], title
    )
    flash("Task added successfully!")
    return redirect("/")


@app.route("/delete_task/<int:task_id>")
@login_required
def delete_task(task_id):
    # delete a task
    db.execute(
        "DELETE FROM tasks WHERE id = ? AND user_id = ?", task_id, session["user_id"]
    )
    flash("Task deleted!")
    return redirect("/")


@app.route("/toggle_task/<int:task_id>")
@login_required
def toggle_task(task_id):
    # toggle task completion
    task = db.execute(
        "SELECT * FROM tasks WHERE id = ? AND user_id = ?", task_id, session["user_id"]
    )

    if len(task) != 1:
        return apology("task not found")

    new_status = 0 if task[0]["completed"] == 1 else 1
    db.execute("UPDATE tasks SET completed = ? WHERE id = ?", new_status, task_id)
    return redirect("/")


@app.route("/timer")
@login_required
def timer():
    # display pomodoro timer
    user_settings = db.execute("SELECT * FROM users WHERE id = ?", session["user_id"])[
        0
    ]
    tasks = db.execute(
        "SELECT * FROM tasks WHERE user_id = ? AND completed = 0", session["user_id"]
    )

    return render_template("timer.html", settings=user_settings, tasks=tasks)


@app.route("/log_session", methods=["POST"])
@login_required
def log_session():
    # log a complete pomodoro session within database sessions table
    data = request.get_json()
    duration = data.get("duration")
    session_type = data.get("session_type")
    task_id = data.get("task.id")

    if not duration or not session_type:
        return jsonify({"success": False, "error": "Missing data"}), 400

    db.execute(
        "INSERT INTO sessions (user_id, task_id, duration, session_type) VALUES (?, ?, ?, ?)",
        session["user_id"],
        task_id if task_id else None,
        duration,
        session_type,
    )

    return jsonify({"success": True})


@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    # manage pomodoro timers based on account
    if request.method == "POST":
        work_duration = request.form.get("work_duration")
        short_break = request.form.get("short_break")
        long_break = request.form.get("long_break")
        sessions_until_long_break = request.form.get("sessions_until_long_break")

        if (
            not work_duration
            or not short_break
            or not long_break
            or not sessions_until_long_break
        ):
            return apology("must provide all duration values")

        try:
            work_duration = int(work_duration)
            short_break = int(short_break)
            long_break = int(long_break)
            sessions_until_long_break = int(sessions_until_long_break)

            if (
                work_duration < 1
                or short_break < 1
                or long_break < 1
                or sessions_until_long_break < 2
            ):
                return apology("invalid duration values")
        except:
            return apology("durations must be numbers")

        # update db to reflect settings
        db.execute(
            """
            UPDATE users SET work_duration = ?, short_break = ?, long_break = ?, sessions_until_long_break = ? WHERE id = ? """,
            work_duration,
            short_break,
            long_break,
            sessions_until_long_break,
            session["user_id"],
        )

        flash("Settings updated successfully!")
        return redirect("/settings")

    else:
        user_settings = db.execute(
            "SELECT * FROM users WHERE id = ?", session["user_id"]
        )[0]
        return render_template("settings.html", settings=user_settings)

if __name__ == "__main__":
    app.run
