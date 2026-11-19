import { useEffect, useState } from "react";
import { NavLink, Outlet, Link } from "react-router-dom";
import meta from "../data/meta.json";
import { PAGES } from "../lib/pages.js";
import { fmtDate } from "../lib/format.js";

function ScoreBug() {
  return (
    <div className="flex items-stretch text-sm leading-none" aria-label={`Data through ${fmtDate(meta.dataThrough)}`}>
      <span className="bg-live text-white display px-2 py-1.5 text-[13px] tracking-wider">Data</span>
      <span className="bg-panel text-panel-ink num px-2.5 py-1.5 text-[15px]">through {fmtDate(meta.dataThrough)}</span>
    </div>
  );
}

function ThemeToggle() {
  const [theme, setTheme] = useState(() => document.documentElement.dataset.theme || "dark");
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try { localStorage.setItem("theme", theme); } catch (e) { /* storage unavailable */ }
  }, [theme]);
  return (
    <button
      onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
      className="display text-[13px] tracking-wider text-steel hover:text-ink border border-rule px-2 py-1"
      aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
    >
      {theme === "dark" ? "Light" : "Dark"}
    </button>
  );
}

function Ticker() {
  const items = [...meta.ticker, ...meta.ticker];
  return (
    <div className="overflow-hidden border-y border-rule bg-panel text-panel-ink" aria-label="Latest matches in the data">
      <div className="flex">
        <span className="shrink-0 bg-live text-white display text-sm px-3 py-2 z-10">Latest</span>
        <div className="overflow-hidden">
          <ul className="ticker-track flex w-max">
            {items.map((t, i) => (
              <li key={i} className="whitespace-nowrap px-5 py-2 text-[15px]" aria-hidden={i >= meta.ticker.length}>
                <span className="display text-[14px] text-live mr-2">{t.comp}</span>
                <span className="font-semibold">{t.teams}</span>
                <span className="mx-2 opacity-50">|</span>
                {t.result}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}

export default function Layout() {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="sticky top-0 z-20 bg-studio border-b border-rule">
        <div className="mx-auto max-w-6xl px-4 py-3 flex items-center gap-4 flex-wrap">
          <Link to="/" className="display text-2xl tracking-tight">
            Aryan Patel<span className="text-live">.</span>
          </Link>
          <div className="ml-auto flex items-center gap-3">
            <ScoreBug />
            <ThemeToggle />
          </div>
          <nav className="w-full -mx-1 overflow-x-auto [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
            <ul className="flex gap-1 min-w-max">
              {PAGES.filter((p) => p.nav !== false).map((p) => (
                <li key={p.path}>
                  <NavLink
                    to={p.path}
                    className={({ isActive }) =>
                      `display text-[15px] tracking-wide px-2.5 py-1 inline-block ${isActive ? "bg-live text-white" : "text-steel hover:text-ink"}`
                    }
                  >
                    {p.title}
                  </NavLink>
                </li>
              ))}
            </ul>
          </nav>
        </div>
      </header>
      <main className="flex-1">
        <Outlet />
      </main>
      <footer className="mt-16">
        <Ticker />
        <div className="mx-auto max-w-6xl px-4 py-6 text-sm text-steel flex flex-wrap gap-x-6 gap-y-1">
          <span>Data: <a className="underline" href="https://cricsheet.org">Cricsheet</a> ball-by-ball, through {fmtDate(meta.dataThrough)}.</span>
          <span>{meta.nMatches.toLocaleString("en-IN")} matches across {meta.competitions.length} competitions. Afghanistan matches are withheld by Cricsheet.</span>
        </div>
      </footer>
    </div>
  );
}
