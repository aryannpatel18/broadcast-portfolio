// Contact band before the footer on every page (not /contact) + a sticky Contact button on phones. Hidden in print.
import { useState } from "react";
import { Link } from "react-router-dom";
import { EMAIL, LINKEDIN } from "../lib/contact.js";

export function CopyEmail({ className = "" }) {
  const [done, setDone] = useState(false);
  const copy = async () => {
    try { await navigator.clipboard.writeText(EMAIL); setDone(true); setTimeout(() => setDone(false), 1800); } catch { /* clipboard blocked: the address is visible to copy by hand */ }
  };
  return (
    <span className={`inline-flex flex-wrap items-center gap-2 ${className}`}>
      <a href={`mailto:${EMAIL}`} className="font-bold text-[18px] md:text-[22px] underline decoration-2 underline-offset-4 break-all">{EMAIL}</a>
      <button type="button" onClick={copy} className="btn-line !text-[13px] !py-1 !px-2.5" aria-live="polite">{done ? "Copied" : "Copy"}</button>
    </span>
  );
}

export default function ContactBand() {
  return (
    <section className="contact-band onair-band bleed mt-16 no-print" aria-labelledby="contact-band-h">
      <div className="mx-auto max-w-[1200px] px-4 py-10 md:py-14 grid grid-cols-12 gap-x-6 gap-y-6 items-end">
        <div className="col-span-12 lg:col-span-7">
          <div className="label !text-live">Work with me</div>
          <h2 id="contact-band-h" className="head text-[2rem] md:text-[2.8rem] mt-2 max-w-[20ch]">Need on-air numbers for your next match?</h2>
          <p className="text-[16px] text-steel mt-3 max-w-[52ch]">For broadcasters, production companies and stats teams. Every number built from ball-by-ball data, with its sample.</p>
        </div>
        <div className="col-span-12 lg:col-span-5 space-y-4">
          <CopyEmail />
          <div className="flex flex-wrap items-stretch gap-3">
            <a href={`mailto:${EMAIL}?subject=${encodeURIComponent("Notes pack request")}`} className="btn">Request a notes pack</a>
            <a href={LINKEDIN} className="btn btn-line" rel="noopener" target="_blank">LinkedIn</a>
          </div>
        </div>
      </div>
    </section>
  );
}

export function ContactFab() {
  return <Link to="/contact" className="contact-fab btn no-print">Contact</Link>;
}
