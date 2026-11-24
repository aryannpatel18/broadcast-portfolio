// Coverage dot, (i) details toggle, a fact line that uses both, inline (i) notes and the per-page "How to read" legend.
// docs/declutter-brief.md sections 2-3. Details print open.
import { useId, useState } from "react";
import { DOT, dotOf, noUrl, splitFact } from "../lib/facts.js";

export function Dot({ k, why }) {
  const d = DOT[k];
  const tip = why ? `${d.label}: ${why}` : d.label;
  return (
    <span className="dot-wrap relative inline-flex align-middle ml-1.5" tabIndex={0} aria-label={tip}>
      <span aria-hidden="true" className="inline-block w-2 h-2 rounded-full" style={{ background: d.color }} />
      <span role="tooltip" className="dot-tip">{tip}</span>
    </span>
  );
}

// Coverage tag as a dot: c = clear / gap / unchecked (packs/data.py: coverage). Replaces the old text tags.
export function CovDot({ c, note, toVerify = false }) {
  if (!c) return null;
  return <Dot k={dotOf(c, toVerify)} why={noUrl(note)} />;
}

export function InfoButton({ open, onClick, controls, label = "Details" }) {
  return (
    <button type="button" onClick={onClick} aria-expanded={open} aria-controls={controls} title={label}
      className="info-btn no-print ml-1.5 align-middle inline-grid place-items-center w-[18px] h-[18px] rounded-full border border-current text-[11px] leading-none text-steel hover:text-ink">
      <span aria-hidden="true" className="font-serif italic">i</span><span className="sr-only">{open ? "Hide" : "Show"} {label.toLowerCase()}</span>
    </button>
  );
}

export function useInfo() {
  const id = useId();
  const [open, setOpen] = useState(false);
  return { id, open, toggle: () => setOpen((o) => !o) };
}
export function InfoPanel({ info, children, className = "" }) {
  return <div id={info.id} className={`${info.open ? "" : "hidden print:block"} text-[13px] text-steel mt-1.5 max-w-[65ch] ${className}`}>{children}</div>;
}

// Inline (i) for a caveat: <Note>caveat text</Note> after a line; the text opens underneath. Block-level panel, so
// use it at the end of a paragraph or list item. `as` = wrapper tag for the panel ("div" or "span").
export function Note({ children, label = "Details", className = "" }) {
  const info = useInfo();
  if (!children) return null;
  return (
    <>
      <InfoButton open={info.open} onClick={info.toggle} controls={info.id} label={label} />
      <span id={info.id} className={`${info.open ? "block" : "hidden print:block"} text-[13px] text-steel mt-1.5 max-w-[65ch] font-normal normal-case tracking-normal ${className}`} style={{ fontFamily: "var(--font-body)" }}>{children}</span>
    </>
  );
}

export function FactText({ text }) {
  const { parts: [a, since, b] } = splitFact(text);
  return <>{a}{since ? <> <span className="text-steel">{since}</span></> : null}{b}</>;
}

// One fact: text with a grey "since <year>", dot, (i); details = period, sample, why the dot, to verify.
export function Fact({ f, className = "", textClass = "", extra = null }) {
  const info = useInfo();
  const { scope } = splitFact(f.text);
  const tv = f.to_verify ?? f.toVerify;
  const k = dotOf(f.coverage, tv);
  const why = noUrl(f.coverage_note ?? f.note);
  const bits = [scope && `Period: ${scope}`, f.sample && `Sample: ${noUrl(f.sample)}`, `${DOT[k].label}${why ? `: ${why}` : ""}`, tv && "To verify before air", extra].filter(Boolean);
  return (
    <div className={className}>
      <p className={textClass}><FactText text={f.text} /><Dot k={k} why={why} /><InfoButton open={info.open} onClick={info.toggle} controls={info.id} /></p>
      <InfoPanel info={info}>{bits.join(" · ")}.</InfoPanel>
    </div>
  );
}

export function Legend({ className = "" }) {
  return (
    <p className={`text-[13px] text-steel flex flex-wrap items-center gap-x-4 gap-y-1 ${className}`}>
      <span className="display text-[11px]">How to read</span>
      {Object.entries(DOT).map(([k, d]) => <span key={k} className="inline-flex items-center gap-1.5"><span aria-hidden="true" className="w-2 h-2 rounded-full inline-block" style={{ background: d.color }} />{d.label}</span>)}
      <span className="inline-flex items-center gap-1.5"><span aria-hidden="true" className="inline-grid place-items-center w-[16px] h-[16px] rounded-full border border-current text-[10px] font-serif italic">i</span>period, sample and method</span>
    </p>
  );
}

// A small grey caveat line ("data since", sample notes, method notes) folded behind one (i) (declutter brief 3).
export function Caveat({ children, label = "About these numbers", className = "" }) {
  const info = useInfo();
  if (!children) return null;
  return (
    <div className={`text-[12px] text-steel ${className}`}>
      <span className="display text-[10px] align-middle">{label}</span><InfoButton open={info.open} onClick={info.toggle} controls={info.id} label={typeof label === "string" ? label : "About these numbers"} />
      <InfoPanel info={info} className="!text-[13px]">{children}</InfoPanel>
    </div>
  );
}
