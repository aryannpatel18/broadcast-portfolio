// /contact: email (mailto + copy). No form: the site is static.
import { useState } from "react";
import { EMAIL, PITCH } from "../lib/contact.js";

export default function Contact() {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    try { await navigator.clipboard.writeText(EMAIL); setCopied(true); setTimeout(() => setCopied(false), 2000); } catch { setCopied(false); }
  };
  return (
    <section className="mx-auto max-w-[1200px] px-4 pt-10 pb-20">
      <div className="display text-sm text-live">Contact</div>
      <h1 className="head text-[2.4rem] md:text-[4rem] leading-[1.05] mt-2 anim-rise">Ask for a notes pack</h1>
      <p className="mt-4 text-lg max-w-2xl">{PITCH}</p>
      <div className="data-panel cut p-5 sm:p-6 mt-8 max-w-[640px]">
        <div className="display text-[12px]" style={{ color: "var(--acc)" }}>Email</div>
        <a href={`mailto:${EMAIL}`} className="block mt-2 num text-[clamp(1rem,4.6vw,1.6rem)] break-all underline decoration-1 underline-offset-4">{EMAIL}</a>
        <div className="flex flex-wrap gap-3 mt-5">
          <a href={`mailto:${EMAIL}?subject=${encodeURIComponent("Notes pack request")}`} className="display text-[13px] bg-live px-4 py-2">Write an email</a>
          <button onClick={copy} className="display text-[13px] border border-white/40 px-4 py-2 hover:border-[var(--acc)]">{copied ? "Copied" : "Copy address"}</button>
          <span role="status" aria-live="polite" className="sr-only">{copied ? "Email address copied" : ""}</span>
        </div>
      </div>
      <p className="mt-6 text-[14px] text-steel max-w-2xl">Give the teams, date and format, and say where the notes will be used.</p>
    </section>
  );
}
