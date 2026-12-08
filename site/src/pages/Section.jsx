// Group index pages (/competitions, /analysis): one card per page in the group, from lib/pages.js.
import { Link } from "react-router-dom";
import { GROUPS, inGroup, byPath } from "../lib/pages.js";

export default function Section({ group, path }) {
  const g = GROUPS.find((x) => x.id === group);
  const self = byPath[path];
  const list = inGroup(group).filter((p) => p.path !== path && !p.soon);
  return (
    <section className="wrap page">
      <div className="eyebrow">{g.label}</div>
      <h1 className="page-title anim-rise">{self.title}</h1>
      <p className="page-intro">{self.blurb}</p>
      <ul className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-8 gap-y-12 mt-12">
        {list.map((p) => (
          <li key={p.path}>
            <Link to={p.path} className="group block border-t-2 border-ink pt-3 h-full">
              <span className="display text-[18px] group-hover:text-live">{p.title}</span>
              <span className="block text-[15px] mt-1 text-steel">{p.blurb}</span>
            </Link>
          </li>))}
      </ul>
    </section>
  );
}
