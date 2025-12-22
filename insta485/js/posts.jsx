import React, { useState, useEffect } from "react";
import Post from "./post";

export default function Posts({ url }) {

    const [posts, setPosts] = useState([])

    useEffect(() => {
        let ignoreStaleRequest = false;

        fetch(url, { credentials: "same-origin" })
            .then((response) => {
                if (!response.ok) throw Error(response.statusText);
                return response.json();
            })
            .then((data) => {
                if (!ignoreStaleRequest) {
                    setPosts((prev) => [...prev, ...data.results]);
                }
            })
            .catch((error) => console.log(error));

            return () => {
                ignoreStaleRequest = true;
            };
    }, [url]);

    return (
        <>
            {posts.map(post => (
                <Post key={post.url} url={post.url}/>
            ))}
        </>
    );
}