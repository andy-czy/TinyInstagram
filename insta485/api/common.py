"""Utility functions for API functions."""
import hashlib
import flask


def check_password(password, password_db_string):
    """Check if the input password matches the one in database."""
    algorithm, salt, stored_hash = password_db_string.split("$")
    hash_obj = hashlib.new(algorithm)
    hash_obj.update((salt + password).encode("utf-8"))
    return hash_obj.hexdigest() == stored_hash


def check_auth(connection):
    """HTTP Basic Access Authentication."""
    if flask.session.get("logname") is not None:
        return flask.session["logname"]
    if flask.request.authorization is None:
        flask.abort(403)
    username = flask.request.authorization["username"]
    password = flask.request.authorization["password"]
    user_info = connection.execute("SELECT * FROM users WHERE "
                                   "username = ?", (username, )).fetchone()
    if user_info is None:
        flask.abort(404)
    if not check_password(password, user_info["password"]):
        flask.abort(403)
    return username
