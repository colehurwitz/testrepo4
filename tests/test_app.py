"""Tests for the Flask todo API."""
import os
import tempfile

import pytest

from app import app


@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp()
    app.config["DATABASE"] = db_path
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client
    os.close(db_fd)
    os.unlink(db_path)


def test_index(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.get_json()["version"] == "1.0.0"


def test_get_todos_empty(client):
    resp = client.get("/todos")
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_post_creates_todo(client):
    resp = client.post("/todos", json={"title": "Buy milk"})
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["title"] == "Buy milk"
    assert data["done"] == 0
    assert "id" in data
    assert "created_at" in data


def test_post_no_title_returns_400(client):
    resp = client.post("/todos", json={})
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_post_empty_title_returns_400(client):
    resp = client.post("/todos", json={"title": "  "})
    assert resp.status_code == 400


def test_get_todos_returns_created(client):
    client.post("/todos", json={"title": "Task 1"})
    client.post("/todos", json={"title": "Task 2"})
    resp = client.get("/todos")
    assert len(resp.get_json()) == 2


def test_put_updates_todo(client):
    client.post("/todos", json={"title": "Do laundry"})
    resp = client.put("/todos/1", json={"done": True})
    assert resp.status_code == 200
    assert resp.get_json()["done"] == 1


def test_put_not_found_returns_404(client):
    resp = client.put("/todos/999", json={"done": True})
    assert resp.status_code == 404


def test_delete_removes_todo(client):
    client.post("/todos", json={"title": "Temporary"})
    resp = client.delete("/todos/1")
    assert resp.status_code == 204
    assert client.get("/todos").get_json() == []


def test_delete_not_found_returns_404(client):
    resp = client.delete("/todos/999")
    assert resp.status_code == 404
