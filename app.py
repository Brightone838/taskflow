from flask import Flask, render_template, request, redirect, url_for
from models import get_db_connection, create_tables
from task_routes import register_routes  # backend API routes

app = Flask(__name__)
app.secret_key = "your_secret_key"

# Register backend API routes (POST/GET/PATCH)
register_routes(app)

# -------------------- FRONTEND ROUTES --------------------

@app.route("/")
def home_page():
    # Get filter/search params
    status_filter = request.args.get("status")
    assigned_filter = request.args.get("assigned_to")
    search_query = request.args.get("search")

    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM tasks WHERE 1=1"
    params = []

    if status_filter:
        query += " AND status = ?"
        params.append(status_filter)
    if assigned_filter:
        query += " AND assigned_to = ?"
        params.append(assigned_filter)
    if search_query:
        query += " AND title LIKE ?"
        params.append(f"%{search_query}%")

    cursor.execute(query, params)
    tasks = cursor.fetchall()
    conn.close()

    return render_template("index.html", tasks=tasks)

@app.route("/add-task", methods=["POST"])
def add_task_form():
    title = request.form.get("title")
    description = request.form.get("description", "")
    assigned_to = request.form.get("assigned_to")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (title, description, status, assigned_to) VALUES (?, ?, ?, ?)",
        (title, description, assigned_to if assigned_to else None, "Open")
    )
    conn.commit()
    conn.close()
    return redirect(url_for("home_page"))

@app.route("/update-task/<int:id>", methods=["POST"])
def update_task_form(id):
    new_status = request.form.get("status")

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tasks SET status = ? WHERE id = ?",
        (new_status, id)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("home_page"))

# -------------------- RUN APP --------------------
if __name__ == "__main__":
    create_tables()  # Ensure DB tables exist
    app.run(debug=True)
