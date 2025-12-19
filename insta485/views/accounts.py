"""Functions related to accounts."""
import os
from pathlib import Path
import flask
import insta485
from .common import set_new_password, check_password, save_file


@insta485.app.route("/accounts/login/")
def show_login():
    """Show login page."""
    if flask.session.get("logname") is not None:
        return flask.redirect("/")

    context = {}
    return flask.render_template("login.html", **context)


@insta485.app.route("/accounts/create/")
def show_create():
    """Show create account page."""
    if flask.session.get("logname") is not None:
        return flask.redirect("/accounts/edit/")

    context = {}
    return flask.render_template("create.html", **context)


@insta485.app.route("/accounts/edit/")
def show_edit():
    """Show edit account page."""
    if flask.session.get("logname") is None:
        return flask.redirect("/accounts/login/")

    logname = flask.session["logname"]
    connection = insta485.model.get_db()
    user = connection.execute("SELECT * FROM users WHERE username =?",
                              (logname, )).fetchone()

    context = {"logname": logname, "user": user}
    return flask.render_template("edit.html", **context)


@insta485.app.route("/accounts/delete/")
def show_delete():
    """Show delete account page."""
    if flask.session.get("logname") is None:
        return flask.abort(403)

    logname = flask.session["logname"]

    context = {"logname": logname}
    return flask.render_template("delete.html", **context)


@insta485.app.route("/accounts/password/")
def show_password_page():
    """Show change password page."""
    if flask.session.get("logname") is None:
        return flask.abort(403)

    logname = flask.session["logname"]

    context = {"logname": logname}
    return flask.render_template("password.html", **context)


def handle_login(connection):
    """Handle user login."""
    username = flask.request.form["username"]
    password = flask.request.form["password"]

    if username is None or password is None:
        flask.abort(400)
    user_info = connection.execute("SELECT * FROM users "
                                   "WHERE users.username = ?",
                                   (username, )).fetchone()
    if user_info is None:
        flask.abort(403)
    if not check_password(password, user_info["password"]):
        flask.abort(403)
    flask.session["logname"] = username


def handle_create_account(connection):
    """Handle create new account."""
    file = flask.request.files["file"]
    username = flask.request.form["username"]
    fullname = flask.request.form["fullname"]
    email = flask.request.form["email"]
    password = flask.request.form["password"]
    if file is None or username is None or fullname is None \
            or email is None or password is None:
        flask.abort(400)
    if_user_exists = connection.execute("SELECT 1 FROM users WHERE "
                                        "username = ?",
                                        (username, )).fetchone()
    if if_user_exists is not None:
        flask.abort(409)
    filename = save_file(file)
    password = set_new_password(password)
    connection.execute("INSERT INTO users (username, fullname, email, "
                       "filename, password) VALUES (?, ?, ?, ?, ?)",
                       (username, fullname, email, filename, password))
    flask.session["logname"] = username


def handle_edit_account(connection):
    """Handle edit account."""
    if flask.session.get("logname") is None:
        flask.abort(403)

    logname = flask.session["logname"]
    fullname = flask.request.form["fullname"]
    email = flask.request.form["email"]
    file = flask.request.files.get("file")
    if fullname is not None:
        connection.execute("UPDATE users SET fullname = ? WHERE "
                           "username = ?", (fullname, logname))
    if email is not None:
        connection.execute("UPDATE users SET email = ? WHERE "
                           "username = ?", (email, logname))
    if file is not None and file.filename != "":
        filename = save_file(file)
        old_file = connection.execute("SELECT filename FROM users "
                                      "WHERE username = ?",
                                      (logname, )).fetchone()["filename"]
        old_file = \
            insta485.app.config["UPLOAD_FOLDER"]/Path(old_file)
        os.remove(old_file)
        connection.execute("UPDATE users SET filename = ? "
                           "WHERE username = ?", (filename, logname))


def handle_delete_account(connection):
    """Handle delete account."""
    if flask.session.get("logname") is None:
        flask.abort(403)

    logname = flask.session["logname"]
    user_img_path = connection.execute("SELECT filename FROM users "
                                       "WHERE username = ?",
                                       (logname, )).fetchone()["filename"]
    user_img_path = \
        insta485.app.config["UPLOAD_FOLDER"]/Path(user_img_path)
    os.remove(user_img_path)
    post_imgs = connection.execute("SELECT filename FROM posts WHERE "
                                   "owner = ?", (logname, )).fetchall()
    for img in post_imgs:
        img["filename"] = \
            insta485.app.config["UPLOAD_FOLDER"]/Path(img["filename"])
        os.remove(img["filename"])
    connection.execute("DELETE FROM users WHERE username = ?", (logname, ))
    flask.session.pop("logname", None)


def handle_update_password(connection):
    """Handle update password."""
    if flask.session.get("logname") is None:
        flask.abort(403)

    logname = flask.session["logname"]
    old_password = flask.request.form["password"]
    new_password1 = flask.request.form["new_password1"]
    new_password2 = flask.request.form["new_password2"]
    if new_password1 != new_password2:
        flask.abort(403)
    user_password = connection.execute("SELECT password FROM users "
                                       "WHERE username = ?",
                                       (logname, )).fetchone()["password"]
    if not check_password(old_password, user_password):
        flask.abort(403)
    new_password = set_new_password(new_password1)
    connection.execute("UPDATE users SET password = ? WHERE "
                       "username = ?", (new_password, logname))


@insta485.app.route("/accounts/", methods=["POST"])
def handle_accounts():
    """Update databse when a user makes changes to the account."""
    operation = flask.request.form["operation"]
    connection = insta485.model.get_db()
    target = flask.request.args.get('target', '/')
    if operation == "login":
        handle_login(connection)
    elif operation == "create":
        handle_create_account(connection)
    elif operation == "edit_account":
        handle_edit_account(connection)
    elif operation == "delete":
        handle_delete_account(connection)
    elif operation == "update_password":
        handle_update_password(connection)

    return flask.redirect(target)


@insta485.app.route("/accounts/logout/", methods=["POST"])
def handle_logout():
    """Logout."""
    flask.session.pop("logname", None)
    return flask.redirect("/accounts/login/")


@insta485.app.route("/accounts/auth/")
def handle_auth():
    """Auth: used for AWS deployment."""
    if flask.session.get("logname") is None:
        return flask.abort(403)

    return flask.Response(status=200)
