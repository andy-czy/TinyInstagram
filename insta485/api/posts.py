"""REST API for posts."""
import flask
import insta485
from .common import check_auth


@insta485.app.route('/api/v1/')
def show_services():
    """Return a list of services available."""
    context = {
        "comments": "/api/v1/comments/",
        "likes": "/api/v1/likes/",
        "posts": "/api/v1/posts/",
        "url": "/api/v1/"
    }
    return flask.jsonify(**context)


@insta485.app.route('/api/v1/posts/')
def get_posts():
    """Retun N newest post urls and ids."""
    connection = insta485.model.get_db()
    username = flask.request.authorization['username']
    password = flask.request.authorization['password']
    check_auth(connection, username, password)
    size = flask.request.args.get("size", default=10, type=int)
    page = flask.request.args.get("page", default=0, type=int)
    if size <= 0 or page < 0:
        flask.abort(400)
    max_len = connection.execute("SELECT MAX(p.postid) AS max_id FROM posts "
                                  "AS p LEFT JOIN following AS f ON "
                                  "f.followee = p.owner AND f.follower = ? "
                                  "WHERE p.owner = ? OR f.followee IS NOT NULL",
                                  (username, username)).fetchone()["max_id"]
    postid_lte = flask.request.args.get("postid_lte", default=max_len, type=int)
    results = connection.execute("SELECT p.postid FROM posts AS p LEFT JOIN "
                                 "following AS f ON p.owner = f.followee AND "
                                 "f.follower = ? WHERE (p.owner = ? OR "
                                 "f.followee IS NOT NULL) AND p.postid <= ? "
                                 "ORDER BY p.postid DESC LIMIT ? OFFSET ?",
                                 (username, username, postid_lte,
                                  size, page * size)).fetchall()
    for result in results:
        result["url"] = f"/api/v1/posts/{result["postid"]}/"
        result["postid"] = int(result["postid"])
    next = ""
    if len(results) == size:
        page += 1
        next = f"/api/v1/posts/?size={size}&page={page}&postid_lte={postid_lte}"
    url = flask.request.path
    if flask.request.query_string:
        url = f"{flask.request.path}?{flask.request.query_string.decode()}"
    context = {"url": url, "results": results, "next": next}
    return flask.jsonify(**context)


@insta485.app.route('/api/v1/posts/<int:postid_url_slug>/')
def get_post(postid_url_slug):
    """Return post on postid.

    Example:
    {
      "created": "2017-09-28 04:33:28",
      "imgUrl": "/uploads/122a7d27ca1d7420a1072f695d9290fad4501a41.jpg",
      "owner": "awdeorio",
      "ownerImgUrl": "/uploads/e1a7c5c32973862ee15173b0259e3efdb6a391af.jpg",
      "ownerShowUrl": "/users/awdeorio/",
      "postShowUrl": "/posts/1/",
      "postid": 1,
      "url": "/api/v1/posts/1/"
    }
    """
    connection = insta485.model.get_db()
    username = flask.request.authorization['username']
    password = flask.request.authorization['password']
    check_auth(connection, username, password)

    post = connection.execute("SELECT * FROM posts WHERE postid = ?", (postid_url_slug, )).fetchone()
    if post is None:
        flask.abort(404)
    context = {
        "created": "2017-09-28 04:33:28",
        "imgUrl": "/uploads/122a7d27ca1d7420a1072f695d9290fad4501a41.jpg",
        "owner": "awdeorio",
        "ownerImgUrl": "/uploads/e1a7c5c32973862ee15173b0259e3efdb6a391af.jpg",
        "ownerShowUrl": "/users/awdeorio/",
        "postShowUrl": f"/posts/{postid_url_slug}/",
        "postid": postid_url_slug,
        "url": flask.request.path,
    }
    return flask.jsonify(**context)
