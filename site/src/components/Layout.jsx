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
  const { pathname } = useLocation();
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
      <footer className="wrap mt-12 pill-room">
        <div className="rule2" />
        <div className="py-4 text-sm text-steel flex flex-wrap gap-x-6 gap-y-1">
          <span>Data: <a className="underline" href="https://cricsheet.org">Cricsheet</a> ball-by-ball, through <span className="num">{fmtDate(meta.dataThrough)}</span>.</span>
          <span><span className="num">{meta.nMatches.toLocaleString("en-IN")}</span> matches across {meta.competitions.length} competitions. Afghanistan matches are withheld by Cricsheet.</span>
        </div>
      </footer>
    </div>
  );
}
