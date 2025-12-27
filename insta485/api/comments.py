"""REST API for comments."""
import flask
import insta485
from .common import check_auth


@insta485.app.route('/api/v1/comments/', methods=["POST"])
def create_comment():
    """Create a new comment."""
    db_connection = insta485.model.get_db()
    username = check_auth(db_connection)

    postid = flask.request.args.get("postid")
    if postid is None:
        flask.abort(404)
    post_exists = db_connection.execute("SELECT 1 FROM posts WHERE "
                                        "postid = ?",
                                        (postid, )).fetchone()
    if post_exists is None:
        flask.abort(404)

    text = flask.request.form.get("text")
    if text is None:
        text = flask.request.get_json()["text"]
    db_connection.execute("INSERT INTO comments (owner, postid, text) "
                          "VALUES (?, ?, ?)",
                          (username, postid, text))
    commentid = db_connection.execute("SELECT last_insert_rowid() "
                                      "AS commentid "
                                      "FROM comments").fetchone()["commentid"]
    context = {"commentid": commentid}
    context["lognameOwnsThis"] = True
    context["owner"] = username
    context["ownerShowUrl"] = f"/users/{username}/"
    context["text"] = text
    context["url"] = f"/api/v1/comments/{commentid}/"

    return flask.jsonify(**context), 201


@insta485.app.route('/api/v1/comments/<int:commentid>/', methods=["DELETE"])
def delete_comment(commentid):
    """Delete one comment."""
    connection = insta485.model.get_db()
    username = check_auth(connection)

    comment = connection.execute("SELECT owner FROM comments WHERE "
                                 "commentid = ?", (commentid, )).fetchone()
    if comment is None:
        flask.abort(404)
    if comment["owner"] != username:
        flask.abort(403)
    connection.execute("DELETE FROM comments WHERE commentid = ?",
                       (commentid, ))
    return flask.Response(status=204)
