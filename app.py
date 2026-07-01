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
    data = request.get_json()
    todo = {"id": len(todos) + 1, "title": data.get("title", ""), "done": False}
    todos.append(todo)
    return jsonify(todo), 201

@app.route("/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id):
    for todo in todos:
        if todo["id"] == todo_id:
            todo["done"] = request.get_json().get("done", todo["done"])
            return jsonify(todo)
    return jsonify({"error": "Not found"}), 404

@app.route("/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    for todo in todos:
        if todo["id"] == todo_id:
            todos.remove(todo)
            return jsonify({"result": True}), 200
    return jsonify({"error": "Not found"}), 404

if __name__ == "__main__":
    app.run(debug=True, port=5000)
