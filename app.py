from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

# ---------- DATABASE ----------
def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            duration INTEGER NOT NULL,
            date TEXT,
            start_time TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- ROUTES ----------

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        subject = request.form["subject"].strip().lower()

        if not subject:
           return redirect("/")

        duration = int(request.form["duration"])

        if duration <= 0:
            return redirect("/")

        now = datetime.now()

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO study_sessions (subject, duration, date, start_time) VALUES (?, ?, ?, ?)",
            (subject, duration, now.date(), now.strftime("%H:%M"))
        )
        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    conn = get_db_connection()
    sessions = conn.execute("SELECT * FROM study_sessions").fetchall()
    conn.close()

    subject_data = {}
    time_slots = {"Morning": 0, "Afternoon": 0, "Evening": 0, "Night": 0}

    for s in sessions:
        subject_data[s["subject"]] = subject_data.get(s["subject"], 0) + s["duration"]
        hour = int(s["start_time"].split(":")[0])

        if 5 <= hour <= 11:
            time_slots["Morning"] += s["duration"]
        elif 12 <= hour <= 16:
            time_slots["Afternoon"] += s["duration"]
        elif 17 <= hour <= 21:
            time_slots["Evening"] += s["duration"]
        else:
            time_slots["Night"] += s["duration"]

    return render_template(
        "dashboard.html",
        sessions=sessions,
        subject_data=subject_data,
        time_slots=time_slots
    )


@app.route("/edit/<int:session_id>", methods=["GET", "POST"])
def edit_session(session_id):
    conn = get_db_connection()

    if request.method == "POST":
        subject = request.form["subject"]
        duration = int(request.form["duration"])

        if duration <= 0:
            return redirect("/dashboard")

        conn.execute(
            "UPDATE study_sessions SET subject=?, duration=? WHERE id=?",
            (subject, duration, session_id)
        )
        conn.commit()
        conn.close()
        return redirect("/dashboard")

    session = conn.execute(
        "SELECT * FROM study_sessions WHERE id=?",
        (session_id,)
    ).fetchone()
    conn.close()

    return render_template("edit.html", session=session)


@app.route("/delete/<int:session_id>")
def delete_session(session_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM study_sessions WHERE id=?", (session_id,))
    conn.commit()
    conn.close()
    return redirect("/dashboard")


if __name__ == "__main__":
    app.run(debug=True)
