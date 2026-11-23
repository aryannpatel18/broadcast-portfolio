// Grouped navigation (site-wide since 23 Nov 2026, docs/nav-hubs-plan.md). Desktop: one sticky row of groups with dropdown panels (one-line blurb
// per page). Mobile (<768px): "Menu" opens a full-screen grouped sheet. Keyboard: Enter/Space/ArrowDown open a group and focus
// its first link, ArrowUp/Down move, Esc closes and returns focus. Built from lib/pages.js so titles and blurbs stay in one list.
import { useEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { PAGES } from "../lib/pages.js";

const P = Object.fromEntries(PAGES.map((p) => [p.path, p]));
export const GROUPS = [
  { id: "match", label: "Match Centre", items: [P["/upcoming"], P["/pre-match"], P["/live"]] },
  { id: "leagues", label: "Leagues", items: [P["/bbl"], P["/wpl"],
    { path: "/upcoming?for=india", title: "India home season", blurb: "Upcoming packs for India's home series: Sri Lanka and the Border-Gavaskar Tests." }] },
  { id: "analysis", label: "Analysis", items: [P["/swingers"], P["/turning-points"], P["/captains-call"], P["/storylines"]] },
  { id: "graphics", label: "Graphics", link: P["/graphics"] },
  { id: "about", label: "About", link: P["/about"] },
];

// a page belongs to a group by path; /upcoming?for=india belongs to Leagues, plain /upcoming (and /packs) to Match Centre
const inGroup = (g, path, search) => {
  const india = path === "/upcoming" && new URLSearchParams(search).get("for") === "india";
  return (g.link ? [g.link] : g.items).some((p) => {
    const [base, q] = p.path.split("?");
    if (q) return india && path === base;
    if (base === "/upcoming") return !india && (path === base || path.startsWith("/packs/"));
    return path === base || path.startsWith(base + "/");
  });
};

function Dropdown({ g, open, setOpen, current }) {
  const btn = useRef(null), panel = useRef(null);
  const links = () => [...(panel.current?.querySelectorAll("a") || [])];
  const onKey = (e) => {
    const l = links(), i = l.indexOf(document.activeElement);
    if (e.key === "Escape") { setOpen(null); btn.current?.focus(); }
    else if (e.key === "ArrowDown") { e.preventDefault(); l[Math.min(i + 1, l.length - 1)]?.focus(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); i <= 0 ? btn.current?.focus() : l[i - 1].focus(); }
  };
  useEffect(() => { if (open === g.id && panel.current?.dataset.kb === "1") { links()[0]?.focus(); panel.current.dataset.kb = ""; } }, [open]);
  const isOpen = open === g.id;
  return (
    <li className="relative" onMouseEnter={() => setOpen(g.id)} onMouseLeave={() => setOpen(null)} onKeyDown={onKey}>
      <button ref={btn} aria-expanded={isOpen} aria-controls={`nav-${g.id}`}
        onClick={() => setOpen(isOpen ? null : g.id)}
        onKeyDown={(e) => { if (["Enter", " ", "ArrowDown"].includes(e.key)) { e.preventDefault(); if (panel.current) panel.current.dataset.kb = "1"; setOpen(g.id); } }}
        className={`display text-[13px] px-3 py-2.5 inline-flex items-center gap-1.5 border-b-[3px] ${current ? "border-live" : "border-transparent"} hover:text-live`}>
        {g.label}<span aria-hidden="true" className="text-[9px]">▼</span>
      </button>
      <div id={`nav-${g.id}`} ref={panel} hidden={!isOpen}
        className="absolute left-0 top-full z-50 w-[340px] data-panel cut p-2 nav-drop">
        <ul>
          {g.items.map((p) => (
            <li key={p.path}>
              <Link to={p.path} onClick={() => setOpen(null)} className="block px-3 py-2.5 hover:bg-[color-mix(in_srgb,var(--panel-ink)_8%,transparent)] focus:outline focus:outline-2 focus:outline-[var(--acc)]">
                <span className="display text-[13px]" style={{ color: "var(--acc)" }}>{p.title}</span>
                <span className="block text-[13px] leading-snug opacity-80 mt-0.5">{p.blurb}</span>
              </Link>
            </li>))}
        </ul>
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
        const f = [...ref.current.querySelectorAll("a,button")]; const a = f[0], z = f[f.length - 1];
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
      {GROUPS.map((g) => (
        <section key={g.id} className="mt-6">
          <h2 className="display text-[12px] text-live">{g.label}</h2>
          <ul className="mt-2">
            {(g.link ? [g.link] : g.items).map((p) => (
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
  return (
    <nav data-nav2 aria-label="Main" className="sticky top-0 z-40 bg-studio border-b border-rule">
      <div className="mx-auto max-w-[1200px] px-4 flex items-center justify-between">
        <ul className="hidden md:flex items-center gap-1">
          {GROUPS.map((g) => g.link ? (
            <li key={g.id}>
              <Link to={g.link.path} className={`display text-[13px] px-3 py-2.5 inline-block border-b-[3px] ${inGroup(g, pathname, search) ? "border-live" : "border-transparent"} hover:text-live`}>{g.label}</Link>
            </li>
          ) : <Dropdown key={g.id} g={g} open={open} setOpen={setOpen} current={inGroup(g, pathname, search)} />)}
        </ul>
        <button className="md:hidden display text-[13px] py-2.5 inline-flex items-center gap-2" aria-haspopup="dialog" aria-expanded={menu} onClick={() => setMenu(true)}>
          <span aria-hidden="true" className="inline-block w-4 border-t-2 border-b-2 border-current h-2.5 relative"><span className="absolute left-0 right-0 top-[2px] border-t-2 border-current" /></span>
          Menu
        </button>
        <Link to="/contact" className="display text-[13px] bg-live text-[var(--on-live)] px-4 py-1.5 my-1">Contact</Link>
      </div>
      {menu && <MobileMenu onClose={() => setMenu(false)} />}
    </nav>
  );
}
