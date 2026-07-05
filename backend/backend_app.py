from __future__ import annotations

from typing import Any

from flask import Flask, jsonify, request
from flask.typing import ResponseReturnValue
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

Post = dict[str, Any]

POSTS: list[Post] = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]

SORTABLE_FIELDS = ("title", "content")
SORT_DIRECTIONS = ("asc", "desc")


def find_post_by_id(post_id: int) -> Post | None:
    for post in POSTS:
        if post["id"] == post_id:
            return post
    return None


def next_post_id() -> int:
    return max((post["id"] for post in POSTS), default=0) + 1


def validate_post_data(data: Any) -> list[str]:
    missing = []
    if not isinstance(data, dict):
        return ["title", "content"]
    for field in ("title", "content"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            missing.append(field)
    return missing


@app.route("/api/posts", methods=["GET"])
def get_posts() -> ResponseReturnValue:
    sort_field = request.args.get("sort")
    direction = request.args.get("direction")

    if sort_field is None and direction is None:
        return jsonify(POSTS)

    if sort_field not in SORTABLE_FIELDS:
        return jsonify({"error": f"Invalid sort field. Use one of: {', '.join(SORTABLE_FIELDS)}."}), 400
    if direction is not None and direction not in SORT_DIRECTIONS:
        return jsonify({"error": f"Invalid direction. Use one of: {', '.join(SORT_DIRECTIONS)}."}), 400

    reverse = direction == "desc"
    sorted_posts = sorted(POSTS, key=lambda post: post[sort_field].lower(), reverse=reverse)
    return jsonify(sorted_posts)


@app.route("/api/posts", methods=["POST"])
def add_post() -> ResponseReturnValue:
    data = request.get_json(silent=True)
    missing = validate_post_data(data)
    if missing:
        return jsonify({"error": f"Missing or empty fields: {', '.join(missing)}."}), 400
    assert isinstance(data, dict)

    new_post: Post = {
        "id": next_post_id(),
        "title": data["title"].strip(),
        "content": data["content"].strip(),
    }
    POSTS.append(new_post)
    return jsonify(new_post), 201


@app.route("/api/posts/<int:post_id>", methods=["DELETE"])
def delete_post(post_id: int) -> ResponseReturnValue:
    post = find_post_by_id(post_id)
    if post is None:
        return jsonify({"error": f"Post with id {post_id} was not found."}), 404
    POSTS.remove(post)
    return jsonify({"message": f"Post with id {post_id} has been deleted successfully."})


@app.route("/api/posts/<int:post_id>", methods=["PUT"])
def update_post(post_id: int) -> ResponseReturnValue:
    post = find_post_by_id(post_id)
    if post is None:
        return jsonify({"error": f"Post with id {post_id} was not found."}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be valid JSON."}), 400

    title = data.get("title")
    content = data.get("content")
    if isinstance(title, str) and title.strip():
        post["title"] = title.strip()
    if isinstance(content, str) and content.strip():
        post["content"] = content.strip()
    return jsonify(post)


@app.route("/api/posts/search", methods=["GET"])
def search_posts() -> ResponseReturnValue:
    title_query = request.args.get("title", "").strip().lower()
    content_query = request.args.get("content", "").strip().lower()

    if not title_query and not content_query:
        return jsonify([])

    results = [
        post
        for post in POSTS
        if (title_query and title_query in post["title"].lower())
        or (content_query and content_query in post["content"].lower())
    ]
    return jsonify(results)


@app.errorhandler(404)
def not_found(error: Exception) -> ResponseReturnValue:
    return jsonify({"error": "Not found."}), 404


@app.errorhandler(405)
def method_not_allowed(error: Exception) -> ResponseReturnValue:
    return jsonify({"error": "Method not allowed."}), 405


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
