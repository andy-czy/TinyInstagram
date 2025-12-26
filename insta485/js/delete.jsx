import React from "react";

function deleteComment({ commentid }) {
    return fetch(`/api/v1/comments/${commentid}/`, {
        method: "DELETE",
        credentials: "same-origin",
    }).then((res) => {
        if (!res.ok) throw new Error(res.status);
    });
}

export default function DeleteButton({ commentid, onDelete }) {

    const handleClick = () => {
        deleteComment({commentid})
            .then(() => {
                onDelete(commentid);
            })
            .catch(console.log);
    }

    return (
        <button data-testid="delete-comment-button" className="delete-comment" onClick={handleClick}>
            Delete comment
        </button>
    )
}