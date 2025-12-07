import os
from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

# DB config (Postgres on RDS). Fallback to SQLite for local dev.
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

if DB_HOST and DB_NAME and DB_USER and DB_PASSWORD:
    DB_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
else:
    DB_URL = "sqlite:///students.db"

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", "dev-secret-key")
engine = create_engine(DB_URL, pool_pre_ping=True)

def init_db():
    with engine.begin() as conn:
        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS students (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            email VARCHAR(255) NOT NULL UNIQUE,
            course VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """))

try:
    init_db()
except OperationalError:
    # If RDS unreachable at start, app will still boot; init will run on first request when engine is available.
    pass

@app.route("/")
def index():
    with engine.connect() as conn:
        res = conn.execute(text("SELECT id, name, email, course, created_at FROM students ORDER BY id DESC"))
        students = res.fetchall()
    return render_template("index.html", students=students)

@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form.get("name","").strip()
        email = request.form.get("email","").strip().lower()
        course = request.form.get("course","").strip()
        if not (name and email and course):
            flash("All fields are required.", "error")
            return redirect(url_for("add_student"))
        try:
            with engine.begin() as conn:
                conn.execute(text("INSERT INTO students (name, email, course) VALUES (:name, :email, :course)"),
                             {"name": name, "email": email, "course": course})
            flash("Student added.", "success")
        except Exception as e:
            # simple handling for unique email constraint or DB errors
            flash(f"Error adding student: {e}", "error")
        return redirect(url_for("index"))
    return render_template("add.html")

@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM students WHERE id = :id"), {"id": student_id})
    flash("Student deleted.", "success")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
