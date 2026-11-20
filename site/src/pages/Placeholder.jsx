export default function Placeholder({ page }) {
  return (
    <section className="mx-auto max-w-[1200px] px-4 pt-12">
      <h1 className="head text-[2.6rem] md:text-[4rem] anim-rise">{page.title}</h1>
      <p className="mt-4 text-lg max-w-xl">{page.blurb}</p>
      <p className="mt-2 text-steel">In production: this piece goes through analysis and review before it airs here.</p>
    </section>
  );
}
