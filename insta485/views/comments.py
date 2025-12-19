"""Functions related to user comments."""
import flask
import insta485


@insta485.app.route("/comments/", methods=["POST"])
def update_comments():
    """Update database when a user create or delete a comment."""
    if flask.session.get("logname") is None:
        return flask.redirect("/accounts/login/")

    logname = flask.session["logname"]

    target = flask.request.args.get("target", "/")
    connection = insta485.model.get_db()
    operation = flask.request.form["operation"]
    if operation == "create":
        postid = flask.request.form["postid"]
        text = flask.request.form["text"]
        connection.execute("INSERT INTO comments (owner, postid, text) "
                           "VALUES (?, ?, ?)", (logname, postid, text))
    else:
        commentid = flask.request.form["commentid"]
        comment_owner = connection.execute("SELECT owner FROM comments "
                                           "WHERE commentid = ?",
                                           (commentid, )).fetchone()["owner"]
        if comment_owner != logname:
            return flask.abort(403)
        connection.execute("DELETE FROM comments WHERE "
                           "commentid = ?", (commentid, ))

    return flask.redirect(target)
