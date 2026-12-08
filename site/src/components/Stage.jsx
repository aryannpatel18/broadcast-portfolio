import { useEffect, useRef, useState } from "react";
import { toPng } from "html-to-image";
import { fmtDate } from "../lib/format.js";

/* A fixed 1920x1080 on-air stage, scaled to the width it's given. The stage always uses the studio look (design brief v2: near-black, gold, team stripes),
   whatever the page theme, because it is a TV graphic. */
export const STAGE_W = 1920, STAGE_H = 1080;

export function Footer({ dataThrough, footer }) {
  return (
    <div className="absolute left-0 right-0 bottom-0 h-[96px] flex flex-col justify-center px-[72px] text-[22px] leading-tight"
      style={{ background: "#03050a", color: "#8b93a7" }}>
      <div className="flex items-center gap-5">
        <span className="display text-[24px] tracking-wider whitespace-nowrap" style={{ color: "#E8B04B" }}>{footer.source || "Cricsheet ball-by-ball"}</span>
        <span className="flex-1 min-w-0" style={{ fontSize: `${footer.sample}${footer.coverage}`.length > 110 ? 18 : 22 }}>data through {fmtDate(dataThrough)} · {footer.sample} · coverage: {footer.coverage}</span>
        <span className="display text-[24px] tracking-wider whitespace-nowrap" style={{ color: "#F5F3EE" }}>Aryan Patel</span>
      </div>
      {footer.note && <div className="whitespace-nowrap text-[20px] mt-1">{footer.note}</div>}
    </div>
  );
}

export default function Stage({ id, dataThrough, footer, children, filename, bare = false }) {
  const outer = useRef(null);
  const inner = useRef(null);
  const [scale, setScale] = useState(0.3);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);

  useEffect(() => {
    if (bare) { setScale(1); return; }          // full-size export: exactly 1920x1080
    const el = outer.current;
    const ro = new ResizeObserver(([e]) => setScale(e.contentRect.width / STAGE_W));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  async function exportPng() {
    setBusy(true);
    setErr(null);
    try {
      await document.fonts.ready;
      const url = await toPng(inner.current, { width: STAGE_W, height: STAGE_H, pixelRatio: 1, cacheBust: true,
        style: { transform: "none", transformOrigin: "top left" } });
      const a = document.createElement("a");
      a.href = url;
      a.download = `${filename || id}.png`;
      a.click();
    } catch (e) {
      setErr("Export failed in this browser. Use the command-line export (scripts/export_png.mjs).");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <div className={bare ? "" : "monitor"}>
      <div ref={outer} className="relative overflow-hidden"
        style={bare ? { width: STAGE_W, height: STAGE_H } : { width: "100%", aspectRatio: "16 / 9" }}>
        <div ref={inner} data-stage={id} className="onair absolute top-0 left-0 overflow-hidden"
          style={{ width: STAGE_W, height: STAGE_H, transform: `scale(${scale})`, transformOrigin: "top left",
            background: "linear-gradient(120deg,#05070d 0%,#111a33 60%,#05070d 100%)", color: "#F5F3EE", fontFamily: "'Inter Tight', Arial, sans-serif" }}>
          {children}
          <Footer dataThrough={dataThrough} footer={footer} />
        </div>
      </div>
      </div>
      {!bare && <div className="flex items-center gap-3 mt-2 no-print">
        <button onClick={exportPng} disabled={busy}
          className="btn btn-line !py-1.5 !px-3 !text-[12px] disabled:opacity-50">
          {busy ? "Exporting…" : "Export PNG (1920×1080)"}
        </button>
        {err && <span className="text-sm text-steel">{err}</span>}
      </div>}
    </div>
  );
}

/* Shared on-air pieces, sized for the 1920x1080 stage */
export function StageTitle({ kicker, title, sub }) {
  return (
    <div className="absolute left-[72px] top-[64px] right-[72px]">
      {kicker && <div className="display text-[34px] tracking-wider" style={{ color: "#E8B04B" }}>{kicker}</div>}
      <div className="display text-[96px] leading-[0.95] mt-1">{title}</div>
      {sub && <div className="text-[30px] mt-3" style={{ color: "#8b93a7" }}>{sub}</div>}
    </div>
  );
}

export function Strap({ children, style }) {
  return (
    <div className="display text-[40px] inline-block pl-8 pr-20 py-3"
      style={{ background: "#E8B04B", color: "#05070d", clipPath: "polygon(0 0,100% 0,calc(100% - 34px) 100%,0 100%)", ...style }}>
      {children}
    </div>
  );
}
