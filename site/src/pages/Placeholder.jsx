export default function Placeholder({ page }) {
  return (
    <section className="mx-auto max-w-6xl px-4 pt-12">
      <div className="bg-live text-white strap anim-wipe pr-16 py-2.5 pl-4 display text-3xl sm:text-4xl inline-block">{page.title}</div>
      <p className="mt-4 text-lg max-w-xl">{page.blurb}</p>
      <p className="mt-2 text-steel">In production: this piece goes through analysis and review before it airs here.</p>
    </section>
  );
}
