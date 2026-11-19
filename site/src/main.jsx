import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import "./index.css";
import Layout from "./components/Layout.jsx";
import Home from "./pages/Home.jsx";
import Placeholder from "./pages/Placeholder.jsx";
import Upcoming from "./pages/Upcoming.jsx";
import Pack from "./pages/Pack.jsx";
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
          {PAGES.filter((p) => !["/", "/upcoming"].includes(p.path)).map((p) => (
            <Route key={p.path} path={p.path} element={<Placeholder page={p} />} />
          ))}
          <Route path="*" element={<Placeholder page={{ title: "Off air", blurb: "This page doesn't exist." }} />} />
        </Route>
      </Routes>
    </BrowserRouter>
  </StrictMode>
);
