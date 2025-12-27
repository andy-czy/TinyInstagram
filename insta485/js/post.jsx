import React, { useState, useEffect } from "react";
import CommentForm from "./comment";
import DeleteButton from "./delete";
import { createLike, deleteLike } from "./like";
import dayjs from "dayjs";
import relativeTime from "dayjs/plugin/relativeTime";
import utc from "dayjs/plugin/utc";

dayjs.extend(relativeTime);
dayjs.extend(utc);

// The parameter of this function is an object with a string called url inside it.
// url is a prop for the Post component.
export default function Post({ url, postid: postidProp }) {
  /* Display image and post owner of a single post */

  const [imgUrl, setImgUrl] = useState("");
  const [owner, setOwner] = useState("");
  const [postShowUrl, setPostShowUrl] = useState("");
  const [postid, setPostId] = useState(postidProp);
  const [createdRaw, setCreatedRaw] = useState(null);
  const [created, setCreated] = useState("");
  const [ownerImgUrl, setOwnerImgUrl] = useState("");
  const [ownerShowUrl, setOwnerShowUrl] = useState("");
  const [likes, setLikes] = useState(null);
  const [comments, setComments] = useState([]);

  useEffect(() => {
    // Declare a boolean flag that we can use to cancel the API request.
    let ignoreStaleRequest = false;

    // Call REST API to get the post's information
    fetch(url, { credentials: "same-origin" })
      .then((response) => {
        if (!response.ok) throw Error(response.statusText);
        return response.json();
      })
      .then((data) => {
        // If ignoreStaleRequest was set to true, we want to ignore the results of the
        // the request. Otherwise, update the state to trigger a new render.
        if (!ignoreStaleRequest) {
          setPostId(data.postid);
          setImgUrl(data.imgUrl);
          setOwner(data.owner);
          setOwnerImgUrl(data.ownerImgUrl);
          setOwnerShowUrl(data.ownerShowUrl);
          setPostShowUrl(data.postShowUrl);
          setCreatedRaw(data.created);
          setCreated(dayjs.utc(data.created).local().fromNow());
          setLikes(data.likes);
          setComments(data.comments);
        }
      })
      .catch((error) => console.log(error));

    return () => {
      // This is a cleanup function that runs whenever the Post component
      // unmounts or re-renders. If a Post is about to unmount or re-render, we
      // should avoid updating state.
      ignoreStaleRequest = true;
    };
  }, [url]);

  useEffect(() => {
    if (!createdRaw) return;

    const update = () => {
      setCreated(dayjs.utc(createdRaw).local().fromNow());
    };

    update();
    const id = setInterval(update, 60 * 1000);
    return () => clearInterval(id);
  }, [createdRaw]);

  // Render post image and post owner
  return (
    <div className="post">
      <div className="post-header">
        <a href={ownerShowUrl} className="post-owner">
          {ownerImgUrl && (
            <img src={ownerImgUrl} alt={owner} className="userphoto" />
          )}
          <span className="owner-name">{owner}</span>
        </a>

        <a
          href={postShowUrl}
          data-testid="post-time-ago"
          className="post-created"
        >
          {created}
        </a>
      </div>
      {/* check imgurl exists before showing the image */}
      {imgUrl && (
        <img
          src={imgUrl}
          alt="pic"
          className="contentphoto"
          onDoubleClick={() => {
            if (likes.lognameLikesThis) return;

            createLike(postid).then((data) => {
              setLikes((prev) => ({
                ...prev,
                lognameLikesThis: true,
                numLikes: prev.numLikes + 1,
                url: data.url,
              }));
            });
          }}
        />
      )}
      {/* check likes exist before showing the button */}
      {likes && (
        <>
          <button
            data-testid="like-unlike-button"
            onClick={() => {
              if (likes.lognameLikesThis) {
                deleteLike(likes.url).then(() => {
                  setLikes((prev) => ({
                    ...prev,
                    lognameLikesThis: false,
                    numLikes: prev.numLikes - 1,
                    url: null,
                  }));
                });
              } else {
                createLike(postid).then((data) => {
                  setLikes((prev) => ({
                    ...prev,
                    lognameLikesThis: true,
                    numLikes: prev.numLikes + 1,
                    url: data.url,
                  }));
                });
              }
            }}
          >
            {likes.lognameLikesThis ? "unlike" : "like"}
          </button>
          <p>{likes.numLikes == 1 ? "1 like" : `${likes.numLikes} likes`}</p>
        </>
      )}

      {comments.map((comment) => (
        <p key={comment.commentid} className="comment">
          <span className="comment-text">
            <a href={comment.ownerShowUrl}>{comment.owner} </a>
            <span data-testid="comment-text">{comment.text}</span>
          </span>

          {comment.lognameOwnsThis && (
            <DeleteButton
              commentid={comment.commentid}
              onDelete={(id) =>
                setComments((prev) => prev.filter((c) => c.commentid !== id))
              }
            />
          )}
        </p>
      ))}

      <CommentForm
        postid={postid}
        onNewComment={(c) => setComments((prev) => [...prev, c])}
      />
    </div>
  );
}
