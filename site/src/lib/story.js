import { useEffect } from "react";

// Reading time from the story's own copy (methodology left out), at 200 words a minute.
export function readingTime(copy) {
  const words = Object.entries(copy).filter(([k]) => k !== "COPY_METHOD").flatMap(([, paras]) => paras).join(" ").split(/\s+/).length;
  return `${Math.max(1, Math.ceil(words / 200))} min read`;
}

// Browser tab title while a page is open; the site title comes back on leaving.
const SITE_TITLE = "Aryan Patel · On-air cricket numbers";
export function useTitle(title) {
  useEffect(() => { document.title = `${title} · Aryan Patel`; return () => { document.title = SITE_TITLE; }; }, [title]);
}
