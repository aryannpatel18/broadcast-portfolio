// Breadcrumbs on every page except Home. Built from lib/pages.js (group -> page -> parent chain); dynamic pages
// (a pack, a match, a player) set their own last crumb with useCrumb("label").
import { createContext, useContext, useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { GROUPS, PAGES, byPath } from "../lib/pages.js";

const Ctx = createContext({ set: () => {} });

export function CrumbProvider({ children }) {
  const [tail, setTail] = useState(null);
  return <Ctx.Provider value={{ tail, set: setTail }}>{children}</Ctx.Provider>;
}

export function useCrumb(label) {
  const { set } = useContext(Ctx);
  useEffect(() => { set(label); return () => set(null); }, [label]);
}

// dynamic routes whose parent page isn't a path prefix
const PARENT = [[/^\/matches\/\d+$/, "/matches/results"], [/^\/players\/.+/, "/players"]];

function chain(path) {
  const forced = PARENT.find(([re]) => re.test(path));
  if (forced && byPath[forced[1]]) {
    const pg = byPath[forced[1]];
    const g = GROUPS.find((x) => x.id === pg.group);
    return [[...(g && g.label !== pg.title ? [{ path: g.index ? g.path : null, title: g.label }] : []), pg], { path: null }];
  }
  const page = PAGES.filter((p) => p.path !== "/" && (path === p.path || path.startsWith(p.path + "/"))).sort((a, b) => b.path.length - a.path.length)[0];
  if (!page) return [];
  const out = [];
  let p = page;
  while (p) { out.unshift(p); p = p.parent ? byPath[p.parent] : null; }
  const g = GROUPS.find((x) => x.id === page.group);
  // groups with their own index page link to it; others (Matches, Players) are a plain label
  if (g?.index) { if (out[0].path === g.path) out[0] = { path: g.path, title: g.label }; else out.unshift({ path: g.path, title: g.label }); }
  else if (g && out[0].title !== g.label) out.unshift({ path: null, title: g.label });
  return [out, page];
}

export default function Crumbs() {
  const { pathname } = useLocation();
  const { tail } = useContext(Ctx);
  if (pathname === "/") return null;
  const [list, page] = chain(pathname);
  if (!list) return null;
  const exact = page.path === pathname;
  const items = [{ path: "/", title: "Home" }, ...list];
  if (!exact && tail) items.push({ path: null, title: tail });
  return (
    <nav aria-label="Breadcrumb" className="w-full mx-auto max-w-[1200px] px-4 pt-3">
      <ol className="flex flex-wrap items-center gap-x-1.5 display text-[12px] text-steel">
        {items.map((c, i) => {
          const last = i === items.length - 1;
          return (
            <li key={i} className="flex items-center gap-1.5">
              {last || !c.path ? <span aria-current={last ? "page" : undefined} className={last ? "text-ink" : ""}>{c.title}</span>
                : <Link className="hover:text-live" to={c.path}>{c.title}</Link>}
              {!last && <span aria-hidden="true">›</span>}
            </li>);
        })}
      </ol>
    </nav>
  );
}
