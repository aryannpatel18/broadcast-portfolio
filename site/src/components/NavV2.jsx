// Mega-menu (docs/site-ia-plan.md), built from lib/pages.js. Desktop: sticky row of groups; a group with several pages opens a
// full-width panel listing each page with its one-line description. Keyboard: Enter/Space/ArrowDown open and focus the first
// link, arrows move, Esc closes and returns focus. Mobile (<768px): "Menu" opens a full-screen grouped sheet.
import { useEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { GROUPS, PAGES, inGroup } from "../lib/pages.js";
import SearchBox from "./SearchBox.jsx";

const items = (g) => inGroup(g.id).filter((p) => !p.soon);
const groupOf = (path) => {
  const best = PAGES.filter((p) => p.group && p.path !== "/" && (path === p.path || path.startsWith(p.path + "/")))
    .sort((a, b) => b.path.length - a.path.length)[0];
  return best?.group;
};

function Panel({ g, open, setOpen, current }) {
  const btn = useRef(null), panel = useRef(null);
  const list = items(g);
  const isOpen = open === g.id;
  const links = () => [...(panel.current?.querySelectorAll("a") || [])];
  useEffect(() => { if (isOpen && panel.current?.dataset.kb === "1") { links()[0]?.focus(); panel.current.dataset.kb = ""; } }, [isOpen]);
  const onKey = (e) => {
    const l = links(), i = l.indexOf(document.activeElement);
    if (e.key === "Escape") { setOpen(null); btn.current?.focus(); }
    else if (e.key === "ArrowDown") { e.preventDefault(); l[Math.min(i + 1, l.length - 1)]?.focus(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); i <= 0 ? btn.current?.focus() : l[i - 1].focus(); }
  };
  const cls = `display text-[13px] px-3 py-2.5 inline-flex items-center gap-1.5 border-b-[3px] ${current ? "border-live" : "border-transparent"} hover:text-live`;
  if (list.length <= 1) return <li><Link to={list[0]?.path || g.path} className={cls}>{g.label}</Link></li>;
  return (
    <li onMouseEnter={() => setOpen(g.id)} onMouseLeave={() => setOpen(null)} onKeyDown={onKey}>
      <button ref={btn} aria-expanded={isOpen} aria-controls={`mega-${g.id}`} className={cls}
        onClick={() => setOpen(isOpen ? null : g.id)}
        onKeyDown={(e) => { if (["Enter", " ", "ArrowDown"].includes(e.key)) { e.preventDefault(); if (panel.current) panel.current.dataset.kb = "1"; setOpen(g.id); } }}>
        {g.label}<span aria-hidden="true" className="text-[9px]">▼</span>
      </button>
      <div id={`mega-${g.id}`} ref={panel} hidden={!isOpen} className="absolute left-0 right-0 top-full z-50 bg-studio border-y border-rule">
        <div className="mx-auto max-w-[1200px] px-4 py-5">
          <div className="display text-[11px] text-live mb-3">{g.label}</div>
          <ul className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            {list.map((p) => (
              <li key={p.path}>
                <Link to={p.path} onClick={() => setOpen(null)} className="block data-panel cut p-4 h-full hover:outline hover:outline-2 hover:outline-[var(--acc)] focus:outline focus:outline-2 focus:outline-[var(--acc)]">
                  <span className="display text-[14px]" style={{ color: "var(--acc)" }}>{p.title}</span>
                  <span className="block text-[13px] leading-snug opacity-85 mt-1">{p.blurb}</span>
                </Link>
              </li>))}
          </ul>
        </div>
      </div>
    </li>
  );
}

function MobileMenu({ onClose }) {
  const ref = useRef(null);
  useEffect(() => {
    const prev = document.body.style.overflow; document.body.style.overflow = "hidden";
    ref.current?.querySelector("button")?.focus();
    const key = (e) => {
      if (e.key === "Escape") onClose();
      if (e.key === "Tab") {
        const f = [...ref.current.querySelectorAll("a,button,input")]; const a = f[0], z = f[f.length - 1];
        if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
        else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
      }
    };
    document.addEventListener("keydown", key);
    return () => { document.body.style.overflow = prev; document.removeEventListener("keydown", key); };
  }, []);
  return (
    <div ref={ref} role="dialog" aria-modal="true" aria-label="Site menu" className="fixed inset-0 z-[60] bg-studio text-ink overflow-y-auto px-4 pb-10">
      <div className="flex items-center justify-between py-4 border-b-4 border-double border-rule">
        <span className="head text-2xl">Aryan Patel</span>
        <button onClick={onClose} className="display text-[13px] border border-current px-3 py-1.5">Close</button>
      </div>
      <div className="mt-4"><SearchBox wide onDone={onClose} /></div>
      {GROUPS.filter((g) => items(g).length).map((g) => (
        <section key={g.id} className="mt-6">
          <h2 className="display text-[12px] text-live">{g.label}</h2>
          <ul className="mt-2">
            {items(g).map((p) => (
              <li key={p.path} className="border-t border-rule">
                <Link to={p.path} onClick={onClose} className="block py-3">
                  <span className="display text-[15px]">{p.title}</span>
                  <span className="block text-[14px] text-steel leading-snug">{p.blurb}</span>
                </Link>
              </li>))}
          </ul>
        </section>))}
      <Link to="/contact" onClick={onClose} className="mt-8 block text-center display text-[14px] bg-live text-[var(--on-live)] py-3">Contact</Link>
    </div>
  );
}

export default function NavV2() {
  const [open, setOpen] = useState(null);
  const [menu, setMenu] = useState(false);
  const { pathname, search } = useLocation();
  useEffect(() => { setOpen(null); setMenu(false); }, [pathname, search]);
  useEffect(() => {
    const out = (e) => { if (!e.target.closest?.("nav[data-nav2]")) setOpen(null); };
    document.addEventListener("click", out);
    return () => document.removeEventListener("click", out);
  }, []);
  const cur = groupOf(pathname);
  return (
    <nav data-nav2 aria-label="Main" className="sticky top-0 z-40 bg-studio border-b border-rule">
      <div className="relative mx-auto max-w-[1200px] px-4 flex items-center justify-between">
        <ul className="hidden md:flex items-center gap-1">
          {GROUPS.filter((g) => items(g).length).map((g) => <Panel key={g.id} g={g} open={open} setOpen={setOpen} current={cur === g.id} />)}
        </ul>
        <button className="md:hidden display text-[13px] py-2.5 inline-flex items-center gap-2" aria-haspopup="dialog" aria-expanded={menu} onClick={() => setMenu(true)}>
          <span aria-hidden="true" className="inline-block w-4 border-t-2 border-b-2 border-current h-2.5 relative"><span className="absolute left-0 right-0 top-[2px] border-t-2 border-current" /></span>
          Menu
        </button>
        <div className="flex items-center gap-3">
          <div className="hidden lg:block"><SearchBox hotkey /></div>
          <Link to="/contact" className="display text-[13px] bg-live text-[var(--on-live)] px-4 py-1.5 my-1">Contact</Link>
        </div>
      </div>
      {menu && <MobileMenu onClose={() => setMenu(false)} />}
    </nav>
  );
}
