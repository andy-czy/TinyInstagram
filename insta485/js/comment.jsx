import React, { useState } from "react";

function createComment({postid, text}) {
    const body = new URLSearchParams({text});

    return fetch(`/api/v1/comments/?postid=${postid}`, {
        method: "POST",
        credentials: "same-origin",
        headers: {
            content_type: 'application/json',
        },
        body,
    }).then((res) => {
        if (!res.ok) throw new Error(res.status);
        return res.json();
    });
}

export default function CommentForm({ postid, onNewComment }) {
    const [text, setText] = useState("")

    function handleSubmit(e) {
        e.preventDefault();
        if (!text.trim()) return;

        createComment({ postid, text })
            .then((newComment) => {
                onNewComment(newComment);
                setText("");
            })
            .catch(console.log);
    }

    return (
        <form data-testid="comment-form" onSubmit={handleSubmit}>
        <input
            type="text"
            name="text"
            value={text}
            onChange={(e) => setText(e.target.value)}
        />
        </form>
  );
}