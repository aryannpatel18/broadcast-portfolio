// Contact: a small floating "Contact" pill on every page that opens a small popup card (not full screen).
// Closes with X, Esc or a click outside; focus moves into the card and back to the pill. Hidden in print.
// CopyEmail is also used on the Contact page.
import { useEffect, useRef, useState } from "react";
import { EMAIL, LINKEDIN } from "../lib/contact.js";

export function CopyEmail({ className = "", small = false }) {
  const [done, setDone] = useState(false);
  const copy = async () => {
    try { await navigator.clipboard.writeText(EMAIL); setDone(true); setTimeout(() => setDone(false), 1800); } catch { /* clipboard blocked: the address is visible to copy by hand */ }
  };
  return (
    <span className={`inline-flex flex-wrap items-center gap-2 ${className}`}>
      <a href={`mailto:${EMAIL}`} className={`font-bold ${small ? "text-[16px]" : "text-[18px] md:text-[22px]"} underline decoration-2 underline-offset-4 break-all`}>{EMAIL}</a>
      <button type="button" onClick={copy} className="btn-line !text-[13px] !py-1 !px-3" aria-live="polite">{done ? "Copied" : "Copy"}</button>
    </span>
  );
}

export const REQUEST = `mailto:${EMAIL}?subject=${encodeURIComponent("Notes pack request")}&body=${encodeURIComponent("Fixture (teams, date, ground):\nBroadcaster / production:\nWhat you need (pre-match notes, graphics, live lines):\nDeadline:\n")}`;

export default function ContactPill() {
  const [open, setOpen] = useState(false);
  const pill = useRef(null), card = useRef(null);
  const [clash, setClash] = useState(false);
  // Never cover a control: while a link, button or input sits under the pill, the pill steps aside (fades, not clickable).
  useEffect(() => {
    let raf = 0;
    const check = () => {
      raf = 0;
      const el = pill.current;
      if (!el) return;
      const r = el.getBoundingClientRect();
      const pts = [[r.left + 4, r.top + 4], [r.right - 4, r.top + 4], [r.left + 4, r.bottom - 4], [r.right - 4, r.bottom - 4], [r.left + r.width / 2, r.top + r.height / 2]];
      const hit = pts.some(([x, y]) => document.elementsFromPoint(x, y).some((n) => n !== el && !el.contains(n) && !card.current?.contains(n)
        && n.matches?.("a, button, input, select, textarea, [role=tab], summary")));
      setClash(hit);
    };
    const on = () => { if (!raf) raf = requestAnimationFrame(check); };
    window.addEventListener("scroll", on, { passive: true });
    window.addEventListener("resize", on);
    const t = setInterval(on, 1000);       // content that loads or moves without a scroll
    on();
    return () => { window.removeEventListener("scroll", on); window.removeEventListener("resize", on); clearInterval(t); if (raf) cancelAnimationFrame(raf); };
  }, []);
  useEffect(() => {
    if (!open) return undefined;
    card.current?.querySelector("a,button")?.focus();
    const key = (e) => { if (e.key === "Escape") { setOpen(false); pill.current?.focus(); } };
    const down = (e) => { if (!card.current?.contains(e.target) && !pill.current?.contains(e.target)) setOpen(false); };
    document.addEventListener("keydown", key);
    document.addEventListener("pointerdown", down);
    return () => { document.removeEventListener("keydown", key); document.removeEventListener("pointerdown", down); };
  }, [open]);
  return (
    <>
      {open ? (
        <div ref={card} id="contact-pop" role="dialog" aria-modal="false" aria-labelledby="contact-pop-h" className="contact-pop">
          <button type="button" className="absolute top-2 right-2 w-10 h-10 text-[24px] leading-none hover:text-live" aria-label="Close" onClick={() => { setOpen(false); pill.current?.focus(); }}>×</button>
          <h2 id="contact-pop-h" className="font-extrabold text-[20px] leading-tight pr-10">Need stats for your next broadcast?</h2>
          <CopyEmail small className="mt-4" />
          <div className="flex flex-wrap gap-3 mt-4">
            <a href={REQUEST} className="btn">Request a notes pack</a>
            <a href={LINKEDIN} className="btn btn-line" rel="noopener" target="_blank">LinkedIn</a>
          </div>
        </div>) : null}
      <button ref={pill} type="button" className={`contact-pill btn no-print ${clash && !open ? "pill-away" : ""}`} tabIndex={clash && !open ? -1 : 0} aria-expanded={open} aria-controls="contact-pop" onClick={() => setOpen((o) => !o)}>
        Contact
      </button>
    </>
  );
}
