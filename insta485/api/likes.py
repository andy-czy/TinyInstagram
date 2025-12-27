"""REST API for likes."""
import flask
import insta485
from .common import check_auth


@insta485.app.route('/api/v1/likes/', methods=["POST"])
def create_like():
    """Create one like for a specific post."""
    connection = insta485.model.get_db()
    username = check_auth(connection)
    postid = flask.request.args.get("postid")
    if postid is None:
        flask.abort(404)
    post_exists = connection.execute("SELECT 1 FROM posts WHERE postid = ?",
                                     (postid, )).fetchone()
    if post_exists is None:
        flask.abort(404)
    logname_liked = connection.execute("SELECT likeid FROM likes WHERE "
                                       "owner = ? AND postid = ?",
                                       (username, postid)).fetchone()
    if logname_liked is not None:
        likeid = logname_liked["likeid"]
        url = f"/api/v1/likes/{likeid}/"
        context = {"likeid": likeid, "url": url}
        return flask.jsonify(**context)
    connection.execute("INSERT INTO likes (owner, postid) VALUES (?, ?)",
                       (username, postid))
    likeid = connection.execute("SELECT likeid FROM likes WHERE owner = ? "
                                "AND postid = ?",
                                (username, postid)).fetchone()["likeid"]
    url = f"/api/v1/likes/{likeid}/"
    context = {"likeid": likeid, "url": url}
    return flask.jsonify(**context), 201


@insta485.app.route('/api/v1/likes/<int:likeid>/', methods=["DELETE"])
def delete_like(likeid):
    """Delete one like."""
    connection = insta485.model.get_db()
    username = check_auth(connection)

    like = connection.execute("SELECT owner FROM likes WHERE likeid = ?",
                              (likeid, )).fetchone()
    if like is None:
        flask.abort(404)
    if like["owner"] != username:
        flask.abort(403)
    connection.execute("DELETE FROM likes WHERE likeid = ?", (likeid, ))
    return flask.Response(status=204)
