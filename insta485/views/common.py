"""Functions can be used in all pages."""
import uuid
import hashlib
import pathlib
import flask
import insta485


@insta485.app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    """Show uploaded file."""
    if flask.session.get("logname") is None:
        return flask.abort(403)

    filepath = insta485.app.config["UPLOAD_FOLDER"]/pathlib.Path(filename)
    if not filepath.exists():
        return flask.abort(404)
    return flask.send_from_directory(insta485.app.config["UPLOAD_FOLDER"],
                                     filename)


def check_username_exists(username):
    """Check if given username exists in database."""
    connection = insta485.model.get_db()
    cur = connection.execute("SELECT 1 FROM users WHERE "
                             "username = ?", (username, ))
    exists = cur.fetchone() is not None
    return exists


def set_new_password(password):
    """Hash password."""
    algorithm = 'sha512'
    salt = uuid.uuid4().hex
    hash_obj = hashlib.new(algorithm)
    password_salted = salt + password
    hash_obj.update(password_salted.encode('utf-8'))
    password_hash = hash_obj.hexdigest()
    password_db_string = "$".join([algorithm, salt, password_hash])
    return password_db_string


def check_password(password, password_db_string):
    """Check if the input password matches the one in database."""
    algorithm, salt, stored_hash = password_db_string.split("$")
    hash_obj = hashlib.new(algorithm)
    hash_obj.update((salt + password).encode("utf-8"))
    return hash_obj.hexdigest() == stored_hash


def save_file(file):
    """Save uploaded file to disk."""
    filename = file.filename
    stem = uuid.uuid4().hex
    suffix = pathlib.Path(filename).suffix.lower()
    uuid_basename = f"{stem}{suffix}"
    path = insta485.app.config["UPLOAD_FOLDER"]/uuid_basename
    file.save(path)
    return uuid_basename
