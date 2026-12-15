import { StrictMode, Suspense, lazy } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route, Navigate, useLocation, useParams } from "react-router-dom";
// Fonts are self-hosted (same origin) so the PNG export can embed them. Design: Studio Sheet (Anton, Inter Tight, Source Serif 4).
import "@fontsource/inter-tight/400.css";
import "@fontsource/inter-tight/500.css";
import "@fontsource/inter-tight/600.css";
import "@fontsource/inter-tight/700.css";
import "@fontsource/inter-tight/800.css";
import "@fontsource/source-serif-4/400.css";
import "@fontsource/source-serif-4/600.css";
import "@fontsource/anton/400.css";
import "./index.css";
import Layout from "./components/Layout.jsx";
import Home from "./pages/Home.jsx";
import { REDIRECTS } from "./lib/pages.js";

// Every page except Home is its own lazy chunk (docs/site-ia-plan.md, performance).
const Upcoming = lazy(() => import("./pages/Upcoming.jsx"));
const Pack = lazy(() => import("./pages/Pack.jsx"));
const Live = lazy(() => import("./pages/Live.jsx"));
const Graphics = lazy(() => import("./pages/Graphics.jsx"));
const Swingers = lazy(() => import("./pages/Swingers.jsx"));
const Matchups = lazy(() => import("./pages/Matchups.jsx"));
const Turning = lazy(() => import("./pages/Turning.jsx"));
const Captains = lazy(() => import("./pages/Captains.jsx"));
const Bbl = lazy(() => import("./pages/Bbl.jsx"));
const Wpl = lazy(() => import("./pages/Wpl.jsx"));
const Storylines = lazy(() => import("./pages/Storylines.jsx"));
const Match = lazy(() => import("./pages/Match.jsx"));
const Results = lazy(() => import("./pages/Results.jsx"));
const Player = lazy(() => import("./pages/Player.jsx"));
const Search = lazy(() => import("./pages/Search.jsx"));
const Hub = lazy(() => import("./pages/Hub.jsx"));
const Section = lazy(() => import("./pages/Section.jsx"));
const About = lazy(() => import("./pages/About.jsx"));
const Contact = lazy(() => import("./pages/Contact.jsx"));
const TypeTest = lazy(() => import("./pages/TypeTest.jsx"));
const NotFound = lazy(() => import("./pages/NotFound.jsx"));
const PreMatch = lazy(() => import("./pages/PreMatch.jsx"));
const Stories = lazy(() => import("./pages/Stories.jsx"));
const StoryGear = lazy(() => import("./pages/StoryGear.jsx"));

if (new URLSearchParams(location.search).has("static")) document.documentElement.classList.add("static");

function Redirect({ to }) {
  const { search, hash } = useLocation();
  return <Navigate replace to={`${to}${search}${hash}`} />;
}
function PackRedirect() {
  const { slug } = useParams();
  return <Navigate replace to={`/matches/upcoming/${slug}`} />;
}
const Loading = () => <div className="mx-auto max-w-[1200px] px-4 pt-12 display text-sm text-steel" role="status">Loading…</div>;

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <BrowserRouter>
      <Suspense fallback={null}>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<Home />} />
            <Route path="/matches/upcoming" element={<S><Upcoming /></S>} />
            <Route path="/matches/upcoming/:slug" element={<S><Pack /></S>} />
            <Route path="/matches/live" element={<S><Live /></S>} />
            <Route path="/matches/results" element={<S><Results /></S>} />
            <Route path="/matches/:id" element={<S><Match /></S>} />
            <Route path="/competitions" element={<S><Section group="competitions" path="/competitions" /></S>} />
            <Route path="/competitions/bbl" element={<S><Bbl /></S>} />
            <Route path="/competitions/wpl" element={<S><Wpl /></S>} />
            <Route path="/competitions/:key" element={<S><Hub /></S>} />
            <Route path="/analysis" element={<S><Section group="analysis" path="/analysis" /></S>} />
            <Route path="/analysis/matchups" element={<S><Matchups /></S>} />
            <Route path="/analysis/swingers" element={<S><Swingers /></S>} />
            <Route path="/analysis/turning-points" element={<S><Turning /></S>} />
            <Route path="/analysis/captains-call" element={<S><Captains /></S>} />
            <Route path="/analysis/storylines" element={<S><Storylines /></S>} />
            <Route path="/graphics" element={<S><Graphics /></S>} />
            <Route path="/players" element={<S><Search players /></S>} />
            <Route path="/players/:id" element={<S><Player /></S>} />
            <Route path="/search" element={<S><Search /></S>} />
            <Route path="/matches/pre-match" element={<S><PreMatch /></S>} />
            <Route path="/stories" element={<S><Stories /></S>} />
            <Route path="/stories/india-middle-order-gear" element={<S><StoryGear /></S>} />
            <Route path="/about" element={<S><About /></S>} />
            <Route path="/contact" element={<S><Contact /></S>} />
            <Route path="/type-test" element={<S><TypeTest /></S>} />
            {Object.entries(REDIRECTS).map(([from, to]) => <Route key={from} path={from} element={<Redirect to={to} />} />)}
            <Route path="/packs/:slug" element={<PackRedirect />} />
            <Route path="*" element={<S><NotFound /></S>} />
          </Route>
        </Routes>
      </Suspense>
    </BrowserRouter>
  </StrictMode>
);

function S({ children }) {
  return <Suspense fallback={<Loading />}>{children}</Suspense>;
}
