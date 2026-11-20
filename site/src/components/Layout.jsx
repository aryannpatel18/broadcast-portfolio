import { useEffect, useState } from "react";
import { NavLink, Outlet, Link } from "react-router-dom";
import meta from "../data/meta.json";
import { PAGES } from "../lib/pages.js";
import { fmtDate } from "../lib/format.js";

// "Match-day Edition" (docs/design-brief-v2.md): newspaper masthead, ticker under it, data panels below.

function ThemeToggle() {
  const [theme, setTheme] = useState(() => document.documentElement.dataset.theme || "light");
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem("theme", theme); } catch (e) { /* storage unavailable */ }
  }, [theme]);
  return (
    <button
      onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
      className="display text-[11px] border border-current px-2 py-1 hover:text-live"
      aria-label={`Switch to ${theme === "dark" ? "paper (light)" : "studio (dark)"} theme`}
    >
      {theme === "dark" ? "Paper" : "Studio"}
    </button>
  );
}

function Ticker() {
  const items = [...meta.ticker, ...meta.ticker];
  return (
    <div className="flex items-center gap-3 py-2 border-b border-rule overflow-hidden" aria-label="Latest matches in the data">
      <span className="shrink-0 bg-live display text-[11px] px-2 py-0.5">Latest</span>
      <div className="overflow-hidden flex-1">
        <ul className="ticker-track flex w-max">
          {items.map((t, i) => (
            <li key={i} className="whitespace-nowrap pr-8 display text-[11px] font-medium" aria-hidden={i >= meta.ticker.length}>
              <span className="text-live">{t.comp}</span> {t.teams}, {t.result}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

export default function Layout() {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="mx-auto w-full max-w-[1200px] px-4 pt-5">
        <div className="display text-[11px] flex flex-wrap items-center justify-between gap-2">
          <span>The broadcast notebook</span>
          <span className="flex items-center gap-4">
            <span>Data through <span className="num">{fmtDate(meta.dataThrough)}</span></span>
            <Link to="/contact" className="border-b-2 border-current hover:text-live">Contact</Link>
            <ThemeToggle />
          </span>
        </div>
        <div className="rule2 mt-2" />
        <Link to="/" className="block text-center py-3">
          <span className="head block text-[2.75rem] md:text-[4.25rem]">Aryan Patel</span>
          <span className="display block text-[11px] md:text-[13px] mt-1 text-steel">Broadcast stats &amp; graphics · former Baroda U-14 cricketer</span>
        </Link>
        <div className="rule2" />
        <nav className="overflow-x-auto [scrollbar-width:none] [&::-webkit-scrollbar]:hidden border-b border-rule">
          <ul className="flex md:justify-center gap-1 min-w-max py-1">
            {PAGES.filter((p) => p.nav !== false).map((p) => (
              <li key={p.path}>
                <NavLink to={p.path}
                  className={({ isActive }) => `display text-[12px] px-2.5 py-1.5 inline-block ${isActive ? "bg-live" : "hover:text-live"}`}>
                  {p.title}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
        <Ticker />
      </header>
      <main className="flex-1">
        <Outlet />
      </main>
      <footer className="mx-auto w-full max-w-[1200px] px-4 mt-16 pb-8">
        <div className="rule2" />
        <div className="py-4 text-sm text-steel flex flex-wrap gap-x-6 gap-y-1">
          <span>Data: <a className="underline" href="https://cricsheet.org">Cricsheet</a> ball-by-ball, through <span className="num">{fmtDate(meta.dataThrough)}</span>.</span>
          <span><span className="num">{meta.nMatches.toLocaleString("en-IN")}</span> matches across {meta.competitions.length} competitions. Afghanistan matches are withheld by Cricsheet.</span>
        </div>
      </footer>
    </div>
  );
}
