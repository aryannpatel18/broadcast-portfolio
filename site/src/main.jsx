import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router-dom";
// Fonts are self-hosted (same origin) so the PNG export can embed them. Design: docs/design-brief-v2.md.
import "@fontsource/playfair-display/700.css";
import "@fontsource/playfair-display/900.css";
import "@fontsource/source-serif-4/400.css";
import "@fontsource/source-serif-4/600.css";
import "@fontsource/oswald/500.css";
import "@fontsource/oswald/700.css";
import "@fontsource/jetbrains-mono/500.css";
import "@fontsource/jetbrains-mono/700.css";
import "@fontsource/anton/400.css";
import "./index.css";
import Layout from "./components/Layout.jsx";
import Home from "./pages/Home.jsx";
import Placeholder from "./pages/Placeholder.jsx";
import Upcoming from "./pages/Upcoming.jsx";
import Pack from "./pages/Pack.jsx";
import Live from "./pages/Live.jsx";
import Graphics from "./pages/Graphics.jsx";
import Swingers from "./pages/Swingers.jsx";
import Turning from "./pages/Turning.jsx";
import Captains from "./pages/Captains.jsx";
import Bbl from "./pages/Bbl.jsx";
import Wpl from "./pages/Wpl.jsx";
import Storylines from "./pages/Storylines.jsx";
import { PAGES } from "./lib/pages.js";

if (new URLSearchParams(location.search).has("static")) document.documentElement.classList.add("static");

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="/upcoming" element={<Upcoming />} />
          <Route path="/packs/:slug" element={<Pack />} />
          <Route path="/live" element={<Live />} />
          <Route path="/graphics" element={<Graphics />} />
          <Route path="/swingers" element={<Swingers />} />
          <Route path="/turning-points" element={<Turning />} />
          <Route path="/captains-call" element={<Captains />} />
          <Route path="/bbl" element={<Bbl />} />
          <Route path="/wpl" element={<Wpl />} />
          <Route path="/storylines" element={<Storylines />} />
          {PAGES.filter((p) => !["/", "/upcoming", "/live", "/graphics", "/swingers", "/turning-points", "/captains-call", "/bbl", "/wpl", "/storylines"].includes(p.path)).map((p) => (
            <Route key={p.path} path={p.path} element={<Placeholder page={p} />} />
          ))}
          <Route path="*" element={<Placeholder page={{ title: "Off air", blurb: "This page doesn't exist." }} />} />
        </Route>
      </Routes>
    </BrowserRouter>
  </StrictMode>
);
