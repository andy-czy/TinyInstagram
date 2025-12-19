"""
Insta485 index (main) view.

URLs include:
/
"""
import flask
import arrow
import insta485


@insta485.app.route('/')
def show_index():
    """Display / route."""
    if flask.session.get("logname") is None:
        return flask.redirect("/accounts/login/")

    logname = flask.session["logname"]

    # Connect to database
    connection = insta485.model.get_db()

    posts = connection.execute("SELECT p.* FROM posts AS p LEFT JOIN "
                               "following AS f ON f.followee = p.owner "
                               "AND f.follower = ? WHERE p.owner = ? OR "
                               "f.followee IS NOT NULL",
                               (logname, logname)).fetchall()
    posts = sorted(posts, key=lambda p: p["postid"], reverse=True)

    for post in posts:
        post["owner_img_url"] = \
            connection.execute("SELECT filename FROM "
                               "users WHERE username = ?",
                               (post["owner"], )).fetchone()["filename"]
        post["created"] = \
            arrow.get(post["created"]).to('US/Pacific').humanize()
        post["likes"] = \
            connection.execute("SELECT COUNT(*) AS count FROM "
                               "likes WHERE likes.postid = ?",
                               (post["postid"], )).fetchone()["count"]
        post["comments"] = connection.execute("SELECT owner, text FROM "
                                              "comments WHERE "
                                              "comments.postid = ?",
                                              (post["postid"], )).fetchall()
        post["liked"] = False
        liked = connection.execute("SELECT * FROM likes WHERE "
                                   "owner = ? AND likes.postid = ?",
                                   (logname, post["postid"])).fetchall()
        if len(liked) > 0:
            post["liked"] = True

    context = {"logname": logname, "posts": posts}
    return flask.render_template("index.html", **context)
