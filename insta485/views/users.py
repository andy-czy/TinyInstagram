"""Functions related to user pages."""
import flask
import insta485
from .common import check_username_exists


@insta485.app.route('/users/<path:username>/')
def show_user_page(username):
    """Show a user page."""
    if flask.session.get("logname") is None:
        return flask.redirect("/accounts/login/")

    logname = flask.session["logname"]

    if not check_username_exists(username):
        flask.abort(404)

    user = {}
    user["username"] = username

    connection = insta485.model.get_db()
    followed = connection.execute("SELECT COUNT(*) AS count FROM following "
                                  "AS f WHERE f.follower = ? "
                                  "AND f.followee = ?",
                                  (logname, username)).fetchone()
    logname_follows_username = False
    if followed["count"] == 1:
        logname_follows_username = True

    user["logname_follows_username"] = logname_follows_username

    posts = connection.execute("SELECT * FROM posts WHERE "
                               "posts.owner = ?",
                               (username, )).fetchall()
    posts = sorted(posts, key=lambda p: p["postid"], reverse=True)
    user["total_posts"] = len(posts)
    user["posts"] = posts

    followers = connection.execute("SELECT * FROM following AS f WHERE "
                                   "f.followee = ?",
                                   (username, )).fetchall()
    user["followers"] = len(followers)
    followees = connection.execute("SELECT * FROM following AS f WHERE "
                                   "f.follower = ?",
                                   (username, )).fetchall()
    user["followees"] = len(followees)
    fullname = connection.execute("SELECT fullname FROM users WHERE "
                                  "users.username = ?",
                                  (username, )).fetchone()
    user["fullname"] = fullname["fullname"]

    context = {"logname": logname, "user": user}
    return flask.render_template("user.html", **context)


@insta485.app.route('/users/<path:username>/followers/')
def show_user_follower(username):
    """Show the user follower page."""
    if flask.session.get("logname") is None:
        return flask.redirect("/accounts/login/")

    logname = flask.session["logname"]

    if not check_username_exists(username):
        return flask.abort(404)

    connection = insta485.model.get_db()
    followers = connection.execute("SELECT follower AS username, followee "
                                   "FROM following AS f WHERE f.followee = ?",
                                   (username, )).fetchall()
    for follower in followers:
        follower["user_img_url"] = \
            connection.execute("SELECT filename FROM "
                               "users WHERE "
                               "users.username = ?",
                               (follower["username"], )).fetchone()["filename"]
        follower["logname_follows_username"] = False
        followed = \
            connection.execute("SELECT * FROM following AS f WHERE "
                               "f.follower = ? AND f.followee = ?",
                               (logname, follower["username"])).fetchall()
        if len(followed) > 0:
            follower["logname_follows_username"] = True

    context = {"logname": logname, "followers": followers}
    return flask.render_template("followers.html", **context)


@insta485.app.route('/users/<path:username>/following/')
def show_user_following(username):
    """Show the user following page."""
    if flask.session.get("logname") is None:
        return flask.redirect("/accounts/login/")

    logname = flask.session["logname"]

    if not check_username_exists(username):
        return flask.abort(404)

    connection = insta485.model.get_db()
    following = connection.execute("SELECT followee AS username, follower "
                                   "FROM following AS f WHERE f.follower = ?",
                                   (username, )).fetchall()
    for followee in following:
        followee["user_img_url"] = \
            connection.execute("SELECT filename FROM "
                               "users WHERE users.username = ?",
                               (followee["username"], )).fetchone()["filename"]
        followee["logname_follows_username"] = False
        followed = \
            connection.execute("SELECT * FROM following AS f WHERE "
                               "f.follower = ? AND f.followee = ?",
                               (logname, followee["username"])).fetchall()
        if len(followed) > 0:
            followee["logname_follows_username"] = True

    context = {"logname": logname, "following": following}
    return flask.render_template("following.html", **context)


@insta485.app.route("/following/", methods=["POST"])
def handle_following():
    """Update when a user follows or unfollows another user."""
    if flask.session.get("logname") is None:
        return flask.redirect("/accounts/login/")

    logname = flask.session["logname"]

    operation = flask.request.form["operation"]
    username = flask.request.form["username"]
    target = flask.request.args.get("target", "/")
    connection = insta485.model.get_db()
    if operation == "unfollow":
        follow = connection.execute("SELECT * FROM following AS f WHERE "
                                    "f.follower = ? AND f.followee = ?",
                                    (logname, username)).fetchone()
        if follow is None:
            flask.abort(409)
        connection.execute("DELETE FROM following WHERE follower = ? AND "
                           "followee = ?",
                           (logname, username))
    else:
        follow = connection.execute("SELECT * FROM following AS f WHERE "
                                    "f.follower = ? AND f.followee = ?",
                                    (logname, username)).fetchone()
        if follow is not None:
            flask.abort(409)
        connection.execute("INSERT INTO following (follower, followee) "
                           "VALUES (?, ?)",
                           (logname, username))
    return flask.redirect(target)
