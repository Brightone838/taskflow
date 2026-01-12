from flask import request, jsonify
from models import get_db_connection

def register_routes(app):

    @app.route("/tasks", methods=["POST"])
    def create_task():
        data = request.get_json()
        title = data.get("title")
        description = data.get("description", "")
        assigned_to = data.get("assigned_to")

        if not title:
            return jsonify({"error": "Task title is required"}), 400

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (title, description, status, assigned_to) VALUES (?, ?, ?, ?)",
            (title, description, "Open", assigned_to)
        )
        conn.commit()
        conn.close()

        return jsonify({"message": "Task created successfully"}), 201

    @app.route("/tasks", methods=["GET"])
    def get_tasks():
        status_filter = request.args.get("status")
        assigned_filter = request.args.get("assigned_to")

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

        cursor.execute(query, params)
        tasks = cursor.fetchall()
        conn.close()

        task_list = []
        for task in tasks:
            task_list.append({
                "id": task["id"],
                "title": task["title"],
                "description": task["description"],
                "status": task["status"],
                "assigned_to": task["assigned_to"],
                "created_at": task["created_at"]
            })

        return {"tasks": task_list}, 200

    @app.route("/tasks/<int:id>", methods=["PATCH"])
    def update_task_status(id):
        data = request.get_json()
        new_status = data.get("status")

        if new_status not in ["Open", "In Progress", "Done"]:
            return jsonify({"error": "Invalid status"}), 400

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE tasks SET status = ? WHERE id = ?",
            (new_status, id)
        )
        conn.commit()
        conn.close()

        return jsonify({"message": f"Task {id} status updated to {new_status}"}), 200
