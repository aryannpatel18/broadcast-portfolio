// 404 inside the app shell (unknown routes). Real 404s for missing data files come from .htaccess.
import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <section className="mx-auto max-w-[1200px] px-4 pt-12 pb-16">
      <h1 className="head text-[2.6rem] md:text-[4rem] anim-rise">Off air</h1>
      <p className="mt-4 text-lg max-w-xl">This page doesn't exist. <Link className="underline" to="/">Back to the front page</Link> or <Link className="underline" to="/search">search</Link>.</p>
    </section>
  );
}
