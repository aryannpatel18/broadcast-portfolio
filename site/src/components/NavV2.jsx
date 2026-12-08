// Mega-menu (docs/site-ia-plan.md), built from lib/pages.js. Desktop: sticky row of groups; a group with several pages opens a
// full-width panel listing each page with its one-line description. Keyboard: Enter/Space/ArrowDown open and focus the first
// link, arrows move, Esc closes and returns focus. Mobile (<768px): "Menu" opens a full-screen grouped sheet.
import { useEffect, useRef, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { MENU } from "../lib/pages.js";
import SearchBox from "./SearchBox.jsx";

const items = (g) => g.items.filter((p) => !p.soon);
const groupOf = (path) => {
  const all = MENU.flatMap((g) => g.items.filter((p) => p.path && p.path !== "/" && !p.path.startsWith("/#")).map((p) => [g.id, p.path]));
  const best = all.filter(([, p]) => path === p || path.startsWith(p + "/")).sort((a, b) => b[1].length - a[1].length)[0];
  return best?.[0];
};

// One menu item: in-site Link or outside link (new tab), with its optional tag ("coming soon", "demo on request").
export function MenuLink({ p, onClick, className, children }) {
  return p.href
    ? <a href={p.href} target="_blank" rel="noopener" onClick={onClick} className={className}>{children}</a>
    : <Link to={p.path} onClick={onClick} className={className}>{children}</Link>;
}
const Tag = ({ t }) => (t ? <span className="ml-2 align-middle text-[12px] font-semibold uppercase tracking-[0.06em] px-1.5 py-0.5 border border-rule text-steel">{t}</span> : null);

let closer;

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
  const cls = `display text-[13px] px-3 h-full inline-flex items-center gap-2 border-b-[3px] ${current ? "border-live" : "border-transparent"} hover:text-live`;
  if (list.length <= 1) return <li className="flex"><MenuLink p={list[0]} className={cls}>{g.label}</MenuLink></li>;
  return (
    // The item fills the bar's height (no gap above the panel) and closing waits a moment, so the pointer can reach the panel.
    <li className="flex" onMouseEnter={() => { clearTimeout(closer); setOpen(g.id); }} onMouseLeave={() => { closer = setTimeout(() => setOpen((o) => (o === g.id ? null : o)), 250); }} onKeyDown={onKey}>
      <button ref={btn} aria-expanded={isOpen} aria-controls={`mega-${g.id}`} className={cls}
        onClick={() => setOpen(isOpen ? null : g.id)}
        onKeyDown={(e) => { if (["Enter", " ", "ArrowDown"].includes(e.key)) { e.preventDefault(); if (panel.current) panel.current.dataset.kb = "1"; setOpen(g.id); } }}>
        {g.label}<span aria-hidden="true" className="text-[12px]">▼</span>
      </button>
      <div id={`mega-${g.id}`} ref={panel} hidden={!isOpen} className="absolute left-0 right-0 top-full z-50 bg-studio border-y border-rule">
        <div className="wrap py-5">
          <div className="display text-[12px] text-live mb-3">{g.label}</div>
          <ul className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            {list.map((p) => (
              <li key={p.path || p.href}>
                <MenuLink p={p} onClick={() => setOpen(null)} className="block card p-4 h-full hover:border-[var(--acc)] focus:outline focus:outline-2 focus:outline-[var(--acc)]">
                  <span className="font-bold text-[15px]">{p.title}</span><Tag t={p.tag} />
                  <span className="block text-[13px] leading-snug text-steel mt-1">{p.blurb}</span>
                </MenuLink>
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
    <div ref={ref} role="dialog" aria-modal="true" aria-label="Site menu" className="fixed inset-0 z-[60] bg-studio text-ink overflow-y-auto px-4 pb-12">
      <div className="flex items-center justify-between py-4 border-b border-rule">
        <span className="head text-2xl">Aryan Patel</span>
        <button onClick={onClose} className="display text-[13px] border border-current px-3 py-2">Close</button>
      </div>
      <div className="mt-4"><SearchBox wide onDone={onClose} /></div>
      {MENU.filter((g) => items(g).length).map((g) => (
        <section key={g.id} className="mt-6">
          <h2 className="display text-[12px] text-live">{g.label}</h2>
          <ul className="mt-2">
            {items(g).map((p) => (
              <li key={p.path || p.href} className="border-t border-rule">
                <MenuLink p={p} onClick={onClose} className="block py-3">
                  <span className="font-bold text-[16px]">{p.title}</span><Tag t={p.tag} />
                  <span className="block text-[14px] text-steel leading-snug">{p.blurb}</span>
                </MenuLink>
              </li>))}
          </ul>
        </section>))}
      <Link to="/contact" onClick={onClose} className="mt-8 block text-center display text-[14px] bg-live text-[var(--on-live)] py-3">Contact</Link>
    </div>
  );
}

const ICON = "w-9 h-9 inline-grid place-items-center hover:text-live";

function SearchIcon() {
  return <svg aria-hidden="true" viewBox="0 0 20 20" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="8.5" cy="8.5" r="6" /><path d="M13 13l5 5" /></svg>;
}

export function ThemeToggle() {
  const [theme, setTheme] = useState(() => document.documentElement.dataset.theme || "light");
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem("theme", theme); } catch (e) { /* storage unavailable */ }
  }, [theme]);
  const label = `Switch to ${theme === "dark" ? "paper (light)" : "studio (dark)"} theme`;
  return (
    <button onClick={() => setTheme(theme === "dark" ? "light" : "dark")} className={ICON} aria-label={label} title={label}>
      <svg aria-hidden="true" viewBox="0 0 20 20" width="16" height="16"><circle cx="10" cy="10" r="7.5" fill="none" stroke="currentColor" strokeWidth="2" /><path d="M10 2.5a7.5 7.5 0 0 1 0 15z" fill="currentColor" /></svg>
    </button>
  );
}

// Slim bar (docs/declutter-brief.md 1): wordmark left, grouped menu centre, search icon + theme + Contact right.
export default function NavV2() {
  const [open, setOpen] = useState(null);
  const [menu, setMenu] = useState(false);
  const [find, setFind] = useState(false);
  const { pathname, search } = useLocation();
  useEffect(() => { setOpen(null); setMenu(false); setFind(false); }, [pathname, search]);
  useEffect(() => {
    const out = (e) => { if (!e.target.closest?.("nav[data-nav2]")) { setOpen(null); setFind(false); } };
    const key = (e) => {
      if (e.key === "/" && !/input|textarea|select/i.test(document.activeElement?.tagName)) { e.preventDefault(); setFind(true); }
      if (e.key === "Escape") setFind(false);
    };
    document.addEventListener("click", out);
    document.addEventListener("keydown", key);
    return () => { document.removeEventListener("click", out); document.removeEventListener("keydown", key); };
  }, []);
  const cur = groupOf(pathname);
  return (
    <nav data-nav2 aria-label="Main" className="sticky top-0 z-40 bg-studio border-b border-rule">
      <div className="relative wrap h-12 flex items-center gap-4">
        {pathname === "/" ? null : <Link to="/" className="head text-[1.35rem] leading-none whitespace-nowrap shrink-0">Aryan Patel</Link>}
        <ul className="hidden lg:flex flex-1 justify-center items-stretch self-stretch gap-1">
          {MENU.filter((g) => items(g).length).map((g) => <Panel key={g.id} g={g} open={open} setOpen={setOpen} current={cur === g.id} />)}
        </ul>
        <div className="ml-auto lg:ml-0 flex items-center gap-1 shrink-0">
          <button className={ICON} aria-label="Search" aria-expanded={find} aria-controls="site-search" title="Search ( / )" onClick={() => setFind(!find)}><SearchIcon /></button>
          <ThemeToggle />
          <Link to="/contact" className="hidden sm:inline-block display text-[13px] bg-live text-[var(--on-live)] px-4 py-2 ml-2">Contact</Link>
          <button className="lg:hidden display text-[13px] py-3 pl-3 inline-flex items-center gap-2" aria-haspopup="dialog" aria-expanded={menu} onClick={() => setMenu(true)}>
            <span aria-hidden="true" className="inline-block w-4 border-t-2 border-b-2 border-current h-2.5 relative"><span className="absolute left-0 right-0 top-[2px] border-t-2 border-current" /></span>
            Menu
          </button>
        </div>
        {find && (
          <div id="site-search" className="absolute right-4 top-full mt-px z-50 w-[min(calc(100vw-2rem),420px)] bg-studio border border-rule p-3">
            <SearchBox wide autoFocus onDone={() => setFind(false)} />
          </div>)}
      </div>
      {menu && <MobileMenu onClose={() => setMenu(false)} />}
    </nav>
  );
}
