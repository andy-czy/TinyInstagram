"""Functions related to posts."""
import os
import pathlib
import flask
import arrow
import insta485
from .common import save_file


@insta485.app.route('/posts/<path:postid>/')
def show_post(postid):
    """Show post page."""
    if flask.session.get("logname") is None:
        return flask.redirect("/accounts/login/")

    logname = flask.session["logname"]

    connection = insta485.model.get_db()
    post = connection.execute("SELECT p.*, u.filename AS owner_img_url "
                              "FROM posts AS p JOIN users AS u ON "
                              "u.username = p.owner WHERE p.postid = ?",
                              (postid, )).fetchone()
    if post is None:
        return flask.abort(404)

    post["created"] = \
        arrow.get(post["created"]).to('America/Los_Angeles').humanize()
    likes = connection.execute("SELECT * FROM likes WHERE likes.postid = ?",
                               (postid, )).fetchall()
    post["likes"] = len(likes)
    comments = connection.execute("SELECT * FROM comments WHERE postid = ?",
                                  (postid, )).fetchall()
    post["comments"] = comments
    post["liked"] = False
    liked = connection.execute("SELECT * FROM likes WHERE owner = ? AND "
                               "postid = ?",
                               (logname, postid)).fetchall()
    if len(liked) > 0:
        post["liked"] = True

    for comment in post["comments"]:
        if comment["owner"] == logname:
            comment["if_owner"] = True
        else:
            comment["if_owner"] = False

    post["if_owner"] = False
    if post["owner"] == logname:
        post["if_owner"] = True

    context = {"logname": logname, "post": post}
    return flask.render_template("post.html", **context)


@insta485.app.route('/posts/', methods=['POST'])
def handle_post():
    """Handle create and delete posts."""
    if flask.session.get("logname") is None:
        return flask.redirect("/accounts/login/")

    logname = flask.session["logname"]

    connection = insta485.model.get_db()
    target = flask.request.args.get("target", "/users/" + logname + "/")
    operation = flask.request.form["operation"]
    if operation == "create":
        file = flask.request.files["file"]
        if file is None:
            return flask.abort(400)
        filename = save_file(file)
        connection.execute("INSERT INTO posts (filename, owner) VALUES (?, ?)",
                           (filename, logname))
    else:
        postid = flask.request.form["postid"]
        post = connection.execute("SELECT * FROM posts WHERE postid = ?",
                                  (postid, )).fetchone()
        if post is None:
            return flask.abort(404)
        if post["owner"] != logname:
            return flask.abort(403)
        filepath = \
            insta485.app.config["UPLOAD_FOLDER"]/pathlib.Path(post["filename"])
        os.remove(filepath)
        connection.execute("DELETE FROM posts WHERE postid = ?", (postid, ))

    return flask.redirect(target)
