from __future__ import annotations

from collections.abc import Iterator

import pytest
from flask.testing import FlaskClient

import backend_app
from backend_app import app


@pytest.fixture()
def client() -> Iterator[FlaskClient]:
    app.config["TESTING"] = True
    original = [dict(post) for post in backend_app.POSTS]
    yield app.test_client()
    backend_app.POSTS.clear()
    backend_app.POSTS.extend(original)


def test_get_posts(client: FlaskClient) -> None:
    response = client.get("/api/posts")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) == 2


def test_add_post(client: FlaskClient) -> None:
    response = client.post("/api/posts", json={"title": "Neu", "content": "Inhalt"})
    assert response.status_code == 201
    post = response.get_json()
    assert post["title"] == "Neu"
    assert post["id"] == 3


def test_add_post_missing_fields(client: FlaskClient) -> None:
    response = client.post("/api/posts", json={"title": "Nur Titel"})
    assert response.status_code == 400
    assert "content" in response.get_json()["error"]


def test_delete_post(client: FlaskClient) -> None:
    response = client.delete("/api/posts/1")
    assert response.status_code == 200
    assert len(client.get("/api/posts").get_json()) == 1


def test_delete_missing_post(client: FlaskClient) -> None:
    response = client.delete("/api/posts/999")
    assert response.status_code == 404


def test_update_post(client: FlaskClient) -> None:
    response = client.put("/api/posts/1", json={"title": "Geaendert"})
    assert response.status_code == 200
    post = response.get_json()
    assert post["title"] == "Geaendert"
    assert post["content"] == "This is the first post."


def test_update_missing_post(client: FlaskClient) -> None:
    response = client.put("/api/posts/999", json={"title": "x"})
    assert response.status_code == 404


def test_search_posts(client: FlaskClient) -> None:
    response = client.get("/api/posts/search?title=first")
    assert response.status_code == 200
    results = response.get_json()
    assert len(results) == 1
    assert results[0]["id"] == 1


def test_search_without_params(client: FlaskClient) -> None:
    response = client.get("/api/posts/search")
    assert response.get_json() == []


def test_sort_posts_desc(client: FlaskClient) -> None:
    response = client.get("/api/posts?sort=title&direction=desc")
    assert response.status_code == 200
    titles = [post["title"] for post in response.get_json()]
    assert titles == sorted(titles, reverse=True)


def test_sort_invalid_field(client: FlaskClient) -> None:
    response = client.get("/api/posts?sort=quatsch")
    assert response.status_code == 400


def test_sort_invalid_direction(client: FlaskClient) -> None:
    response = client.get("/api/posts?sort=title&direction=falsch")
    assert response.status_code == 400
