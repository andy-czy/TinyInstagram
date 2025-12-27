import React, { useState, useEffect, useCallback } from "react";
import InfiniteScroll from "react-infinite-scroll-component";
import Post from "./post";

export default function Posts({ url }) {
  const [posts, setPosts] = useState([]);
  const [nextUrl, setNextUrl] = useState("");
  const [hasMore, setHasMore] = useState(true);

  const fetchNext = useCallback(() => {
    if (!nextUrl) {
      setHasMore(false);
      return;
    }

    fetch(nextUrl, { credentials: "same-origin" })
      .then((res) => {
        if (!res.ok) throw new Error(res.status);
        return res.json();
      })
      .then((data) => {
        setPosts((prev) => [...prev, ...data.results]);
        setNextUrl(data.next);
        setHasMore(Boolean(data.next));
      })
      .catch(console.log);
  }, [nextUrl]);

  useEffect(() => {
    setPosts([]);
    setHasMore(true);

    fetch(url, { credentials: "same-origin" })
      .then((res) => {
        if (!res.ok) throw new Error(res.status);
        return res.json();
      })
      .then((data) => {
        setPosts(data.results);
        setNextUrl(data.next);
        setHasMore(Boolean(data.next));
      })
      .catch(console.log);
  }, [url]);

  return (
    <InfiniteScroll
      dataLength={posts.length}
      next={fetchNext}
      hasMore={hasMore}
      loader={<p>Loading...</p>}
      endMessage={
        <p style={{ textAlign: "center" }}>
          <b>Yay! You have seen it all</b>
        </p>
      }
    >
      {posts.map((p) => (
        <Post key={p.url} url={p.url} postid={p.postid} />
      ))}
    </InfiniteScroll>
  );
}
