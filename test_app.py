import pytest
from app import app, todos


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        todos.clear()
        yield client


def _create(client, json=None, data=None, content_type=None):
    kwargs = {}
    if json is not None:
        kwargs["json"] = json
    if data is not None:
        kwargs["data"] = data
    if content_type is not None:
        kwargs["content_type"] = content_type
    return client.post("/todos", **kwargs)


def _seed(client, title="Buy milk"):
    resp = _create(client, json={"title": title})
    return resp.get_json()["id"]


# --- POST /todos: valid cases ---

def test_create_valid(client):
    resp = _create(client, json={"title": "Buy milk"})
    assert resp.status_code == 201
    body = resp.get_json()
    assert body["title"] == "Buy milk"
    assert body["done"] is False


def test_create_strips_whitespace(client):
    resp = _create(client, json={"title": "  Buy milk  "})
    assert resp.status_code == 201
    assert resp.get_json()["title"] == "Buy milk"


def test_create_unicode_emoji(client):
    resp = _create(client, json={"title": "Buy 🥛 milk"})
    assert resp.status_code == 201
    assert resp.get_json()["title"] == "Buy 🥛 milk"


def test_create_exactly_200_chars(client):
    title = "a" * 200
    resp = _create(client, json={"title": title})
    assert resp.status_code == 201
    assert resp.get_json()["title"] == title


# --- POST /todos: invalid cases ---

def test_create_missing_body(client):
    resp = client.post("/todos", content_type="application/json")
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_create_not_json(client):
    resp = client.post("/todos", data="not json", content_type="text/plain")
    assert resp.status_code == 400


def test_create_missing_title_key(client):
    resp = _create(client, json={"done": False})
    assert resp.status_code == 422
    body = resp.get_json()
    assert body["error"]["field"] == "title"


def test_create_null_title(client):
    resp = _create(client, json={"title": None})
    assert resp.status_code == 422
    assert resp.get_json()["error"]["field"] == "title"


def test_create_empty_string(client):
    resp = _create(client, json={"title": ""})
    assert resp.status_code == 422
    assert resp.get_json()["error"]["field"] == "title"


def test_create_whitespace_only(client):
    resp = _create(client, json={"title": "   "})
    assert resp.status_code == 422
    assert resp.get_json()["error"]["field"] == "title"


def test_create_title_too_long(client):
    resp = _create(client, json={"title": "a" * 201})
    assert resp.status_code == 422
    assert resp.get_json()["error"]["field"] == "title"


def test_create_title_number(client):
    resp = _create(client, json={"title": 42})
    assert resp.status_code == 422
    assert resp.get_json()["error"]["field"] == "title"


def test_create_title_array(client):
    resp = _create(client, json={"title": ["a", "b"]})
    assert resp.status_code == 422
    assert resp.get_json()["error"]["field"] == "title"


def test_create_title_boolean(client):
    resp = _create(client, json={"title": True})
    assert resp.status_code == 422
    assert resp.get_json()["error"]["field"] == "title"


# --- PUT /todos/<id>: valid cases ---

def test_update_valid_title(client):
    todo_id = _seed(client)
    resp = client.put(f"/todos/{todo_id}", json={"title": "Buy eggs"})
    assert resp.status_code == 200
    assert resp.get_json()["title"] == "Buy eggs"


def test_update_done_only(client):
    todo_id = _seed(client)
    resp = client.put(f"/todos/{todo_id}", json={"done": True})
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["done"] is True
    assert body["title"] == "Buy milk"


def test_update_both_fields(client):
    todo_id = _seed(client)
    resp = client.put(f"/todos/{todo_id}", json={"title": "Buy eggs", "done": True})
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["title"] == "Buy eggs"
    assert body["done"] is True


# --- PUT /todos/<id>: invalid cases ---

def test_update_invalid_title_empty(client):
    todo_id = _seed(client)
    resp = client.put(f"/todos/{todo_id}", json={"title": ""})
    assert resp.status_code == 422
    assert resp.get_json()["error"]["field"] == "title"


def test_update_invalid_title_too_long(client):
    todo_id = _seed(client)
    resp = client.put(f"/todos/{todo_id}", json={"title": "a" * 201})
    assert resp.status_code == 422


def test_update_invalid_title_type(client):
    todo_id = _seed(client)
    resp = client.put(f"/todos/{todo_id}", json={"title": 123})
    assert resp.status_code == 422


def test_update_invalid_done_type(client):
    todo_id = _seed(client)
    resp = client.put(f"/todos/{todo_id}", json={"done": "yes"})
    assert resp.status_code == 422
    assert resp.get_json()["error"]["field"] == "done"


def test_update_missing_body(client):
    todo_id = _seed(client)
    resp = client.put(f"/todos/{todo_id}", content_type="application/json")
    assert resp.status_code == 400


def test_update_not_found(client):
    resp = client.put("/todos/999", json={"done": True})
    assert resp.status_code == 404
