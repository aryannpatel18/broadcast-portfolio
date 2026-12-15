// Layout parts for long-form stories (/stories/<slug>): reading progress, chapter nav (sticky side list on desktop,
// jump menu on phones), pull quote, graphic actions, share buttons and the "About this analysis" box.
import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { EMAIL, LINKEDIN, PERFORMANCE_URL, SITE_URL } from "../lib/contact.js";

const two = (n) => String(n).padStart(2, "0");
export const storyUrl = (slug) => `${SITE_URL}/stories/${slug}`;
export const storyImage = (slug, g) => `/story-images/${slug}-${g}.png`;   // 1200x675, scripts/export_story_png.mjs
const xLink = (text, slug) => `https://x.com/intent/post?text=${encodeURIComponent(text)}&url=${encodeURIComponent(storyUrl(slug))}`;
const linkedInLink = (slug) => `https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(storyUrl(slug))}`;

/* How far through `ref` the reader is (0-1) and the chapter under the top third of the window. */
export function useReading(ref, ids) {
  const [state, setState] = useState({ progress: 0, current: ids[0] });
  useEffect(() => {
    let raf = 0;
    const read = () => {
      raf = 0;
      const el = ref.current;
      if (!el) return;
      const r = el.getBoundingClientRect();
      const span = r.height - window.innerHeight;
      const progress = span > 0 ? Math.min(1, Math.max(0, -r.top / span)) : 1;
      let current = ids[0];
      for (const id of ids) if ((document.getElementById(id)?.getBoundingClientRect().top ?? Infinity) <= window.innerHeight * 0.33) current = id;
      setState((s) => (s.progress === progress && s.current === current ? s : { progress, current }));
    };
    const on = () => { if (!raf) raf = requestAnimationFrame(read); };
    read();
    window.addEventListener("scroll", on, { passive: true });
    window.addEventListener("resize", on);
    return () => { cancelAnimationFrame(raf); window.removeEventListener("scroll", on); window.removeEventListener("resize", on); };
  }, []);
  return state;
}

export function ProgressBar({ value }) {
  return (
    <div aria-hidden="true" className="fixed top-0 inset-x-0 z-50 h-[3px] pointer-events-none no-print">
      <div className="h-full bg-live origin-left" style={{ transform: `scaleX(${value})` }} />
    </div>
  );
}

/* Desktop: sticky list beside the article. */
export function ChapterNav({ chapters, current }) {
  return (
    <nav aria-label="Chapters" className="hidden lg:block no-print">
      <div className="sticky top-[84px]">
        <div className="label mb-3">Chapters</div>
        <ol className="m-0 p-0 list-none border-l border-rule">
          {chapters.map((c, i) => {
            const on = c.id === current;
            return (
              <li key={c.id}>
                <a href={`#${c.id}`} aria-current={on ? "location" : undefined}
                  className={`flex gap-2.5 -ml-px border-l-[3px] pl-3 py-2 text-[14px] leading-snug ${on ? "border-live font-bold text-ink" : "border-transparent text-steel hover:text-ink"}`}>
                  <span className="num">{two(i + 1)}</span><span>{c.title}</span></a>
              </li>);
          })}
        </ol>
      </div>
    </nav>
  );
}

/* Phones and tablets: one sticky line under the site bar that opens the chapter list. */
export function ChapterJump({ chapters, current }) {
  const ref = useRef(null);
  const i = Math.max(0, chapters.findIndex((c) => c.id === current));
  const close = () => { if (ref.current) ref.current.open = false; };
  useEffect(() => {
    const out = (e) => { if (ref.current?.open && !ref.current.contains(e.target)) close(); };
    const key = (e) => { if (e.key === "Escape") close(); };
    document.addEventListener("click", out); document.addEventListener("keydown", key);
    return () => { document.removeEventListener("click", out); document.removeEventListener("keydown", key); };
  }, []);
  return (
    <nav aria-label="Chapters" className="lg:hidden sticky top-[49px] z-30 -mx-5 md:-mx-8 mt-8 bg-studio border-y border-rule no-print">
      <details ref={ref} className="relative group">
        <summary className="list-none [&::-webkit-details-marker]:hidden cursor-pointer flex items-center gap-2 px-5 md:px-8 min-h-[44px] text-[14px]">
          <span className="num text-live">{two(i + 1)}<span className="text-steel">/{two(chapters.length)}</span></span>
          <span className="font-bold truncate">{chapters[i].title}</span>
          <span className="ml-auto text-steel shrink-0">Chapters <span aria-hidden="true" className="inline-block group-open:rotate-180">▾</span></span>
        </summary>
        <ol className="absolute inset-x-0 top-full m-0 p-0 list-none bg-studio border-b border-rule">
          {chapters.map((c, k) => (
            <li key={c.id} className="border-t border-hair">
              <a href={`#${c.id}`} onClick={close} aria-current={k === i ? "location" : undefined}
                className={`flex items-center gap-3 px-5 md:px-8 min-h-[44px] text-[15px] ${k === i ? "font-bold" : ""}`}>
                <span className="num text-steel">{two(k + 1)}</span>{c.title}</a>
            </li>))}
        </ol>
      </details>
    </nav>
  );
}

export function Chapter({ n, id, title, children }) {
  return (
    <section id={id} aria-labelledby={`${id}-h`} className="scroll-mt-[104px] lg:scroll-mt-[72px] mt-14 md:mt-20 first:mt-10 lg:first:mt-0">
      <div className="flex items-center gap-3 mb-3"><span className="big text-live text-[30px]">{two(n)}</span><span aria-hidden="true" className="flex-1 border-t border-rule" /></div>
      <h2 id={`${id}-h`} className="sec-title m-0">{title}</h2>
      {children}
    </section>
  );
}

export function PullQuote({ children }) {
  return (
    <blockquote className="mx-0 my-14 md:my-20 border-l-[4px] border-live pl-5 md:pl-8">
      <p className="m-0 font-extrabold leading-[1.15] tracking-[-0.02em] text-[26px] md:text-[38px] max-w-[22ch] text-balance">{children}</p>
    </blockquote>
  );
}

/* A graphic plus its two small links. `name` describes the graphic for screen readers. */
export function StoryGraphic({ slug, g, name, share, children }) {
  const link = "inline-flex items-center min-h-[40px] underline underline-offset-4 hover:text-live";
  return (
    <div className="mt-7">
      {children}
      <div className="flex gap-5 mt-1 text-[13px] font-semibold text-steel no-print">
        <a className={link} href={storyImage(slug, g)} download={`${slug}-${g}.png`} aria-label={`Download PNG: ${name}`}>Download PNG</a>
        <a className={link} href={xLink(share, slug)} target="_blank" rel="noopener" aria-label={`Share on X: ${name}`}>Share on X</a>
      </div>
    </div>
  );
}

export function ShareRow({ slug, text }) {
  return (
    <div className="mt-14 border-t border-rule pt-6 flex flex-wrap items-center gap-3 no-print">
      <span className="font-bold mr-2">Share this story</span>
      <a className="btn" href={xLink(text, slug)} target="_blank" rel="noopener">Share on X</a>
      <a className="btn btn-line" href={linkedInLink(slug)} target="_blank" rel="noopener">Share on LinkedIn</a>
    </div>
  );
}

export function AboutAnalysis() {
  const a = "underline underline-offset-4 hover:text-live";
  return (
    <aside aria-labelledby="about-analysis" className="card card-key card-pad mt-10">
      <h2 id="about-analysis" className="label m-0">About this analysis</h2>
      <p className="font-extrabold text-[22px] leading-tight mt-3 mb-0">Aryan Patel</p>
      <p className="mt-1 mb-0">Cricket analyst and former Baroda U-14 cricketer, building on-air numbers from ball-by-ball data.</p>
      <ul className="flex flex-wrap gap-x-6 gap-y-3 m-0 mt-5 p-0 list-none text-[15px] font-semibold">
        <li><Link className={a} to="/analysis">More analysis</Link></li>
        <li><Link className={a} to="/graphics">Broadcast graphics</Link></li>
        <li><a className={a} href={PERFORMANCE_URL} target="_blank" rel="noopener">Performance portfolio</a></li>
        <li><a className={a} href={LINKEDIN} target="_blank" rel="noopener">LinkedIn</a></li>
        <li><Link className={a} to="/contact">Contact</Link></li>
        <li><a className={`${a} break-all`} href={`mailto:${EMAIL}`}>{EMAIL}</a></li>
      </ul>
    </aside>
  );
}
