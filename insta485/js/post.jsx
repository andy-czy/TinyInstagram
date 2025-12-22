import React, { useState, useEffect } from "react";
import dayjs from "dayjs";
import relativeTime from "dayjs/plugin/relativeTime";
import utc from "dayjs/plugin/utc";

// The parameter of this function is an object with a string called url inside it.
// url is a prop for the Post component.
export default function Post({ url }) {
  /* Display image and post owner of a single post */

  const [imgUrl, setImgUrl] = useState("");
  const [owner, setOwner] = useState("");
  const [postShowUrl, setPostShowUrl] = useState("")
  const [postid, setPostId] = useState(0)
  const [created, setCreated] = useState("")
  const [ownerImgUrl, setOwnerImgUrl] = useState("")
  const [ownerShowUrl, setOwnerShowUrl] = useState("")
  const [likes, setLikes] = useState({})
  const [comments, setComments] = useState([])

  dayjs.extend(relativeTime);
  dayjs.extend(utc);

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
          setPostId(data.postid)
          setImgUrl(data.imgUrl);
          setOwner(data.owner);
          setOwnerImgUrl(data.ownerImgUrl);
          setOwnerShowUrl(data.ownerShowUrl);
          setPostShowUrl(data.postShowUrl)
          const readableTime = dayjs.utc(data.created).local().fromNow();
          setCreated(readableTime)
          setLikes(data.likes)
          setComments((prev) => [...prev, ...data.comments])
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

  // Render post image and post owner
  return (
    <div className="post">
      <div className="post-header">
        <a href={ownerShowUrl} className="post-owner">
          <img src={ownerImgUrl} alt={owner} className="userphoto" />
          <span className="owner-name">{owner}</span>
        </a>

        <a href={postShowUrl} className="post-created">
          {created}
        </a>
      </div>

      <img src={imgUrl} alt="pic" className="contentphoto" />

      <button data-testid="like-unlike-button">
        {likes.lognameLikesThis ? "unlike": "like"}
      </button>
      <p>{likes.numLikes == 1 ? '1 like': `${likes.numLikes} likes`}</p>

      {comments.map(comment => (
        <p key={comment.commentid} className="comment">
          <span className="comment-text">
            <a href={comment.ownerShowUrl}>{comment.owner} </a> 
            <span data-testid="comment-text">{comment.text}</span>
          </span>

          {comment.lognameOwnsThis && (
            <button data-testid="delete-comment-button" className="delete-comment">
              Delete comment
            </button>
          )}
        </p>
      ))}

      <form data-testid="comment-form" action={`/api/v1/comments/?postid=${postid}`} method="post">
        <input type="text" name="text"/>
      </form>
    </div>
  );
}
