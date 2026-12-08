import { MENU } from "../lib/pages.js";
import { MenuLink } from "./NavV2.jsx";
import { CopyEmail, REQUEST } from "./ContactBand.jsx";
import { LINKEDIN } from "../lib/contact.js";
import { useEffect } from "react";
import { SITE_URL } from "../lib/contact.js";
import { Outlet, useLocation } from "react-router-dom";
import NavV2 from "./NavV2.jsx";
import ContactPill from "./ContactBand.jsx";
import Crumbs, { CrumbProvider } from "./Crumbs.jsx";
import meta from "../data/meta.json";
import { fmtDate } from "../lib/format.js";

// Slim bar on every page; on Home only a small name line above the showcase. Contact = a floating pill + popup on every page.

export default function Layout() {
  const { pathname, hash } = useLocation();
  useEffect(() => {   // menu links like /#big-moments: scroll once the lazy page has rendered the section
    if (!hash) return;
    let n = 0; const t = setInterval(() => { const el = document.getElementById(hash.slice(1)); if (el || ++n > 30) { clearInterval(t); el?.scrollIntoView(); } }, 100);
    return () => clearInterval(t);
  }, [pathname, hash]);
  const home = pathname === "/";
  useEffect(() => {   // canonical + og:url follow the page (no query strings, no trailing slash except the root)
    const url = SITE_URL + (pathname === "/" ? "/" : pathname.replace(/\/+$/, ""));
    document.querySelector('link[rel="canonical"]')?.setAttribute("href", url);
    document.querySelector('meta[property="og:url"]')?.setAttribute("content", url);
  }, [pathname]);
  useEffect(() => {   // printing the pack PDF (scripts/pack_pdf.mjs, ?pdf): relative links resolve to the live site, not the build server
    if (!new URLSearchParams(window.location.search).has("pdf") || document.querySelector("base")) return;
    const b = document.createElement("base");
    b.href = SITE_URL + "/";
    document.head.prepend(b);
  }, []);
  return (
    <div className="min-h-screen flex flex-col">
      <a href="#main" className="sr-only focus:not-sr-only">Skip to content</a>
      {/* Declutter (docs/declutter-brief.md 1): slim bar everywhere; the masthead and ticker only on Home. */}
      <NavV2 />
      {home && (
        <header className="wrap pt-6 md:pt-8">
          <p className="label !text-[color:var(--ink)]">Aryan Patel · Cricket analyst · Broadcast stats &amp; graphics</p>
        </header>)}
      <CrumbProvider>
        {home ? null : <Crumbs />}
        <main id="main" className="flex-1">
          <Outlet />
        </main>
      </CrumbProvider>
      <ContactPill />
      <footer className="site-foot mt-16 pill-room" aria-label="Site footer">
        <div className="wrap py-10 grid gap-10 md:grid-cols-12">
          <div className="md:col-span-3">
            <p className="font-bold text-[17px]">Aryan Patel, cricket analyst</p>
            <p className="text-[14px] text-steel mt-2 max-w-[34ch]">On-air numbers for broadcasters: notes packs, live lines and graphics, built from ball-by-ball data.</p>
          </div>
          <div className="md:col-span-4">
            <p className="eyebrow">Work with me</p>
            <CopyEmail small className="mt-2" />
            <div className="flex flex-wrap gap-3 mt-4">
              <a href={REQUEST} className="font-bold text-[14px] bg-live text-[var(--on-live)] px-4 py-2">Request a notes pack</a>
              <a href={LINKEDIN} target="_blank" rel="noopener" className="font-bold text-[14px] border border-rule px-4 py-2">LinkedIn</a>
            </div>
          </div>
          <nav className="md:col-span-5 grid grid-cols-2 sm:grid-cols-3 gap-x-6 gap-y-5" aria-label="Site map">
            {MENU.map((g) => (
              <div key={g.id}>
                <p className="eyebrow">{g.label}</p>
                <ul className="mt-1.5 space-y-1 text-[14px]">
                  {g.items.filter((p) => !p.soon).map((p) => <li key={p.path || p.href}><MenuLink p={p} className="hover:underline">{p.title}</MenuLink></li>)}
                </ul>
              </div>
            ))}
          </nav>
        </div>
        <div className="wrap border-t border-rule py-4 text-[13px] text-steel flex flex-wrap gap-x-6 gap-y-1">
          <span>Data: <a className="underline" href="https://cricsheet.org">Cricsheet</a> ball-by-ball, through <span className="num">{fmtDate(meta.dataThrough)}</span>.</span>
          <span><span className="num">{meta.nMatches.toLocaleString("en-IN")}</span> matches across {meta.competitions.length} competitions. Afghanistan matches are withheld by Cricsheet.</span>
        </div>
      </footer>
    </div>
  );
}
