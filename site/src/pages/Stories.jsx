// /stories: one card per story, from data/storyList.json (add a story = one entry there + its page + its COPY below).
import { Link } from "react-router-dom";
import list from "../data/storyList.json";
import { COPY as gear } from "../data/stories/india-middle-order-gear.copy.js";
import { storyImage } from "../components/storyLayout.jsx";
import { readingTime, useTitle } from "../lib/story.js";

const COPIES = { "india-middle-order-gear": gear };   // for the reading time

export default function Stories() {
  useTitle("Stories");
  const solo = list.stories.length === 1;   // one story: a wide feature card instead of half a row
  return (
    <section className="wrap page">
      <div className="eyebrow">Stories</div>
      <h1 className="page-title anim-rise">Stories</h1>
      <p className="page-intro">Data stories built from ball-by-ball records, each with broadcast-ready graphics.</p>
      <ul className="grid grid-cols-1 sm:grid-cols-2 gap-6 mt-10 p-0 list-none">
        {list.stories.map((s) => (
          <li key={s.slug} className={solo ? "sm:col-span-2" : ""}>
            <Link to={`/stories/${s.slug}`} className={`group card h-full overflow-hidden ${solo ? "grid md:grid-cols-[3fr_2fr] md:items-center" : "block"}`}>
              <img src={storyImage(s.slug, s.image)} alt="" width="1200" height="675" className="block w-full h-auto" />
              <div className={`card-pad ${solo ? "md:!p-10" : ""}`}>
                <div className="text-[13px] text-steel">{s.date}{COPIES[s.slug] ? ` · ${readingTime(COPIES[s.slug])}` : ""}</div>
                <div className={`font-extrabold leading-tight mt-2 group-hover:text-live ${solo ? "text-[22px] md:text-[30px]" : "text-[22px]"}`}>{s.title}</div>
                <p className="text-[15px] text-steel mt-2 mb-0">{s.summary}</p>
              </div>
            </Link>
          </li>))}
      </ul>
    </section>
  );
}
