import { useEffect } from "react";
import { SITE_URL } from "../lib/contact.js";
import { Outlet, useLocation } from "react-router-dom";
import NavV2 from "./NavV2.jsx";
import ContactBand, { ContactFab } from "./ContactBand.jsx";
import Crumbs, { CrumbProvider } from "./Crumbs.jsx";
import meta from "../data/meta.json";
import { fmtDate } from "../lib/format.js";

// "Match-day Edition" (docs/design-brief-v2.md), decluttered (docs/declutter-brief.md): slim bar on every page; masthead + ticker on Home only.

function Ticker() {
  const items = [...meta.ticker, ...meta.ticker];
  return (
    <div className="flex items-center gap-3 py-2 border-b border-rule overflow-hidden" aria-label="Latest matches in the data">
      <span className="shrink-0 bg-live display text-[12px] px-2 py-0.5">Latest</span>
      <div className="overflow-hidden flex-1">
        <ul className="ticker-track flex w-max">
          {items.map((t, i) => (
            <li key={i} className="whitespace-nowrap pr-8 display text-[12px] font-medium" aria-hidden={i >= meta.ticker.length}>
              <span className="text-live">{t.comp}</span> {t.teams}, {t.result}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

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
        <header className="mx-auto w-full max-w-[1200px] px-4 pt-6 md:pt-8">
          <div className="flex flex-wrap items-baseline justify-between gap-x-6 gap-y-1 pb-3">
            <span className="font-extrabold tracking-[-0.03em] text-[1.6rem] md:text-[2rem] leading-none">Aryan Patel</span>
            <span className="label">Broadcast stats &amp; graphics · former Baroda U-14 cricketer · data through <span className="num">{fmtDate(meta.dataThrough)}</span></span>
          </div>
          <div className="border-t border-rule" />
          <Ticker />
        </header>)}
      <CrumbProvider>
        {home ? null : <Crumbs />}
        <main id="main" className="flex-1">
          <Outlet />
        </main>
      </CrumbProvider>
      {pathname.startsWith("/contact") ? null : <><ContactBand /><ContactFab /></>}
      <footer className="mx-auto w-full max-w-[1200px] px-4 mt-12 pb-8">
        <div className="rule2" />
        <div className="py-4 text-sm text-steel flex flex-wrap gap-x-6 gap-y-1">
          <span>Data: <a className="underline" href="https://cricsheet.org">Cricsheet</a> ball-by-ball, through <span className="num">{fmtDate(meta.dataThrough)}</span>.</span>
          <span><span className="num">{meta.nMatches.toLocaleString("en-IN")}</span> matches across {meta.competitions.length} competitions. Afghanistan matches are withheld by Cricsheet.</span>
        </div>
      </footer>
    </div>
  );
}
