"""Simple Flask todo app for testing."""
from flask import Flask, jsonify, request

app = Flask(__name__)

todos = []

@app.route("/")
def index():
    return jsonify({"message": "Todo API", "version": "1.0.0"})

@app.route("/todos", methods=["GET"])
def get_todos():
    return jsonify(todos)

@app.route("/todos", methods=["POST"])
def create_todo():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": {"message": "Request body must be valid JSON", "field": "body"}}), 400

    if "title" not in data:
        return jsonify({"error": {"message": "Title is required", "field": "title"}}), 422

    title = data["title"]
    if not isinstance(title, str):
        return jsonify({"error": {"message": "Title must be a string", "field": "title"}}), 422

    title = title.strip()
    if not title:
        return jsonify({"error": {"message": "Title must not be empty", "field": "title"}}), 422

    if len(title) > 200:
        return jsonify({"error": {"message": "Title must not exceed 200 characters", "field": "title"}}), 422

    todo = {"id": len(todos) + 1, "title": title, "done": False}
    todos.append(todo)
    return jsonify(todo), 201

@app.route("/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id):
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": {"message": "Request body must be valid JSON", "field": "body"}}), 400

    if "title" in data:
        title = data["title"]
        if not isinstance(title, str):
            return jsonify({"error": {"message": "Title must be a string", "field": "title"}}), 422

        title = title.strip()
        if not title:
            return jsonify({"error": {"message": "Title must not be empty", "field": "title"}}), 422

        if len(title) > 200:
            return jsonify({"error": {"message": "Title must not exceed 200 characters", "field": "title"}}), 422

    if "done" in data and not isinstance(data["done"], bool):
        return jsonify({"error": {"message": "Done must be a boolean", "field": "done"}}), 422

    for todo in todos:
        if todo["id"] == todo_id:
            if "title" in data:
                todo["title"] = data["title"].strip()
            if "done" in data:
                todo["done"] = data["done"]
            return jsonify(todo)
    return jsonify({"error": "Not found"}), 404

if __name__ == "__main__":
    app.run(debug=True, port=5000)
