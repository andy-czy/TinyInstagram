"""Functions related to likes."""
import flask
import insta485

LOGGER = flask.logging.create_logger(insta485.app)


@insta485.app.route("/likes/", methods=["POST"])
def update_likes():
    """Update database when a user like or unlike a post."""
    LOGGER.debug("operation = %s", flask.request.form["operation"])
    LOGGER.debug("postid = %s", flask.request.form["postid"])

    if flask.session.get("logname") is None:
        return flask.redirect("/accounts/login/")

    logname = flask.session["logname"]

    connection = insta485.model.get_db()
    target = flask.request.args.get("target", "/")
    operation = flask.request.form["operation"]
    postid = flask.request.form["postid"]
    if operation == "like":
        if_liked = connection.execute("SELECT * FROM likes WHERE owner = ? "
                                      "AND postid = ?",
                                      (logname, postid)).fetchone()
        if if_liked is not None:
            return flask.abort(409)
        connection.execute("INSERT INTO likes (owner, postid) VALUES (?, ?)",
                           (logname, postid))
    else:
        if_liked = connection.execute("SELECT * FROM likes WHERE owner = ? "
                                      "AND postid = ?",
                                      (logname, postid)).fetchone()
        if if_liked is None:
            return flask.abort(409)
        connection.execute("DELETE FROM likes WHERE owner = ? "
                           "AND postid = ?",
                           (logname, postid))

    return flask.redirect(target)
