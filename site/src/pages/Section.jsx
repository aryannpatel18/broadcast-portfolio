// Group index pages (/competitions, /analysis): one card per page in the group, from lib/pages.js.
import { Link } from "react-router-dom";
import { GROUPS, inGroup, byPath } from "../lib/pages.js";

export default function Section({ group, path }) {
  const g = GROUPS.find((x) => x.id === group);
  const self = byPath[path];
  const list = inGroup(group).filter((p) => p.path !== path && !p.soon);
  return (
    <section className="mx-auto max-w-[1200px] px-4 pt-8 pb-16">
      <div className="display text-sm text-live">{g.label}</div>
      <h1 className="head text-[2.4rem] md:text-[3.6rem] mt-1 anim-rise">{self.title}</h1>
      <p className="mt-2 text-lg max-w-2xl">{self.blurb}</p>
      <ul className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mt-8">
        {list.map((p) => (
          <li key={p.path}>
            <Link to={p.path} className="block data-panel cut p-5 h-full hover:outline hover:outline-2 hover:outline-[var(--acc)]">
              <span className="display text-[16px]" style={{ color: "var(--acc)" }}>{p.title}</span>
              <span className="block text-[14px] mt-1 opacity-85">{p.blurb}</span>
            </Link>
          </li>))}
      </ul>
    </section>
  );
}
