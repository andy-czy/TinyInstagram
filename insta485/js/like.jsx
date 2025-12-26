export function createLike(postid) {
    return fetch(`/api/v1/likes/?postid=${postid}`, {
        method: "POST",
        credentials: "same-origin",
    }).then((res) => {
        if (!res.ok) throw new Error(res.status);
        return res.json();
    });
}

export function deleteLike(likeurl) {
    return fetch(likeurl, {
        method: "DELETE",
        credentials: "same-origin",
    }).then((res) => {
        if (!res.ok) throw new Error(res.status);
    })
}

