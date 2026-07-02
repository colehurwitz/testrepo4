"""Flask todo API with SQLite persistence."""
import os
import sqlite3

from flask import Flask, g, jsonify, request

app = Flask(__name__)
app.config["DATABASE"] = os.path.join(app.instance_path, "todos.db")


def get_db():
    if "db" not in g:
        db_path = app.config["DATABASE"]
        db_dir = os.path.dirname(db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute(
            """CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )"""
        )
    return g.db


@app.teardown_appcontext
def close_connection(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.route("/")
def index():
    return jsonify({"message": "Todo API", "version": "1.0.0"})


@app.route("/todos", methods=["GET"])
def get_todos():
    db = get_db()
    rows = db.execute("SELECT * FROM todos").fetchall()
    return jsonify([dict(row) for row in rows])


@app.route("/todos", methods=["POST"])
def create_todo():
    data = request.get_json()
    title = data.get("title", "").strip() if data else ""
    if not title:
        return jsonify({"error": "Title is required"}), 400
    db = get_db()
    cursor = db.execute("INSERT INTO todos (title) VALUES (?)", (title,))
    db.commit()
    todo = dict(db.execute("SELECT * FROM todos WHERE id = ?", (cursor.lastrowid,)).fetchone())
    return jsonify(todo), 201


@app.route("/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id):
    data = request.get_json()
    done = 1 if data.get("done") else 0
    db = get_db()
    cursor = db.execute("UPDATE todos SET done = ? WHERE id = ?", (done, todo_id))
    db.commit()
    if cursor.rowcount == 0:
        return jsonify({"error": "Not found"}), 404
    todo = dict(db.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone())
    return jsonify(todo)


@app.route("/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    db = get_db()
    cursor = db.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    db.commit()
    if cursor.rowcount == 0:
        return jsonify({"error": "Not found"}), 404
    return "", 204


@app.errorhandler(sqlite3.Error)
def handle_db_error(error):
    app.logger.error("Database error: %s", error)
    return jsonify({"error": "Database operation failed"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
