import data from "../data/graphics.json";
import Stage from "../components/Stage.jsx";
import { TEMPLATES } from "../components/graphics.jsx";
import { fmtDate } from "../lib/format.js";
import { Caveat } from "../components/Dot.jsx";

// ?only=<id> renders one stage at full width (used by the command-line PNG export).
export default function Graphics() {
  const q = new URLSearchParams(location.search);
  const only = q.get("only");
  const list = only ? data.graphics.filter((g) => g.id === only) : data.graphics;
  if (only && q.get("stage") === "full" && list.length) {
    // Bare 1920x1080 stage over everything, for scripts/export_png.mjs
    const g = list[0], T = TEMPLATES[g.template];
    return (
      <div className="fixed inset-0 z-50" style={{ background: "#05070d" }}>
        <Stage id={g.id} dataThrough={data.dataThrough} footer={g.footer} bare><T g={g} /></Stage>
      </div>
    );
  }
  return (
    <section className="mx-auto max-w-[1200px] px-4 pt-10">
      {!only && (
        <>
          <div className="display text-sm text-live">Graphics</div>
          <h1 className="head text-[2.6rem] md:text-[4rem] mt-2 anim-rise">Graphics package</h1>
          <p className="mt-4 text-lg max-w-[65ch]">On-air templates filled from ball-by-ball data; each exports as a 1920×1080 PNG.</p>
          <Caveat className="mt-2">Each 16:9 frame carries its data, sample and coverage in the footer. Data through {fmtDate(data.dataThrough)}.</Caveat>
        </>
      )}
      <div className="mt-8 grid gap-14">
        {list.map((g) => {
          const T = TEMPLATES[g.template];
          return (
            <article key={g.id} id={g.id}>
              {!only && <h2 className="display text-2xl sm:text-3xl border-b border-rule pb-1 mb-3">{g.title}</h2>}
              <Stage id={g.id} dataThrough={data.dataThrough} footer={g.footer} filename={`graphic-${g.id}`}>
                <T g={g} />
              </Stage>
              {!only && <p className="mt-2 text-steel">{g.caption}</p>}
            </article>
          );
        })}
      </div>
    </section>
  );
}
