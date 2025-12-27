"""REST API for posts."""
import flask
import insta485
from .common import check_auth


@insta485.app.route('/api/v1/')
def show_services():
    """Return a list of services available."""
    context = {
        "comments": "/api/v1/comments/",
        "likes": "/api/v1/likes/",
        "posts": "/api/v1/posts/",
        "url": "/api/v1/"
    }
    return flask.jsonify(**context)


@insta485.app.route('/api/v1/posts/')
def get_posts():
    """Retun N newest post urls and ids."""
    connection = insta485.model.get_db()
    username = check_auth(connection)
    size = flask.request.args.get("size", default=10, type=int)
    page = flask.request.args.get("page", default=0, type=int)
    if size <= 0 or page < 0:
        flask.abort(400)
    max_len = connection.execute("SELECT MAX(p.postid) AS max_id FROM posts "
                                 "AS p LEFT JOIN following AS f ON "
                                 "f.followee = p.owner AND f.follower = ? "
                                 "WHERE p.owner = ? OR f.followee "
                                 "IS NOT NULL",
                                 (username, username)).fetchone()["max_id"]
    postid_lte = \
        flask.request.args.get("postid_lte", default=max_len, type=int)
    results = connection.execute("SELECT p.postid FROM posts AS p LEFT JOIN "
                                 "following AS f ON p.owner = f.followee AND "
                                 "f.follower = ? WHERE (p.owner = ? OR "
                                 "f.followee IS NOT NULL) AND p.postid <= ? "
                                 "ORDER BY p.postid DESC LIMIT ? OFFSET ?",
                                 (username, username, postid_lte,
                                  size, page * size)).fetchall()
    for result in results:
        result["url"] = f"/api/v1/posts/{result["postid"]}/"
        result["postid"] = int(result["postid"])
    next_url = ""
    if len(results) == size:
        page += 1
        next_url = \
            f"/api/v1/posts/?size={size}&page={page}&postid_lte={postid_lte}"
    url = flask.request.path
    if flask.request.query_string:
        url = f"{flask.request.path}?{flask.request.query_string.decode()}"
    context = {"url": url, "results": results, "next": next_url}
    return flask.jsonify(**context)


@insta485.app.route('/api/v1/posts/<int:postid_url_slug>/')
def get_post(postid_url_slug):
    """Return post on postid."""
    connection = insta485.model.get_db()
    username = check_auth(connection)

    post = connection.execute("SELECT * FROM posts WHERE postid = ?",
                              (postid_url_slug, )).fetchone()
    if post is None:
        flask.abort(404)

    context = {}

    owner_img = connection.execute("SELECT filename FROM users "
                                   "WHERE username = ?",
                                   (post["owner"], )).fetchone()["filename"]
    num_likes = connection.execute("SELECT COUNT(1) AS count FROM likes "
                                   "WHERE postid = ?",
                                   (postid_url_slug, )).fetchone()["count"]
    logname_likes = connection.execute("SELECT likeid FROM likes "
                                       "WHERE owner = ? AND postid = ?",
                                       (username, postid_url_slug)).fetchone()
    if logname_likes is None:
        context["likes"] = \
            {"lognameLikesThis": False, "numLikes": num_likes, "url": None}
    else:
        like_url = f"/api/v1/likes/{logname_likes["likeid"]}/"
        context["likes"] = \
            {"lognameLikesThis": True, "numLikes": num_likes, "url": like_url}

    comments = connection.execute("SELECT commentid, owner, text "
                                  "FROM comments WHERE postid = ?",
                                  (postid_url_slug, )).fetchall()
    for comment in comments:
        comment["ownerShowUrl"] = f"/users/{comment["owner"]}/"
        comment["url"] = f"/api/v1/comments/{comment["commentid"]}/"
        comment["lognameOwnsThis"] = False
        if username == comment["owner"]:
            comment["lognameOwnsThis"] = True

    context["comments"] = comments
    context["owner"] = post["owner"]
    context["postid"] = post["postid"]
    context["url"] = flask.request.path
    context["created"] = post["created"]
    context["imgUrl"] = f"/uploads/{post["filename"]}"
    context["ownerShowUrl"] = f"/users/{post["owner"]}/"
    context["ownerImgUrl"] = f"/uploads/{owner_img}"
    context["postShowUrl"] = f"/posts/{postid_url_slug}/"
    context["comments_url"] = f"/api/v1/comments/?postid={postid_url_slug}"
    return flask.jsonify(**context)
