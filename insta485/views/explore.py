"""Functions related to explore page."""
import flask
import insta485


@insta485.app.route('/explore/')
def show_explore():
    """Show explore page."""
    if flask.session.get("logname") is None:
        return flask.redirect("/accounts/login/")

    logname = flask.session["logname"]

    connection = insta485.model.get_db()
    not_following = connection.execute("SELECT u.username, u.filename AS "
                                       "user_img_url FROM users AS u "
                                       "LEFT JOIN following AS f ON "
                                       "f.followee = u.username AND "
                                       "f.follower = ? WHERE f.followee "
                                       "IS NULL AND u.username != ?",
                                       (logname, logname)).fetchall()

    context = {"logname": logname, "not_following": not_following}
    return flask.render_template("explore.html", **context)
