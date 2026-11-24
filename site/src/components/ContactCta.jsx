// Short contact strip with a Contact button (pack page footer, About). Hidden in print.
import { Link } from "react-router-dom";
import { PITCH } from "../lib/contact.js";

export default function ContactCta({ className = "" }) {
  return (
    <div className={`border-t-[3px] border-double border-ink pt-4 flex flex-wrap items-center gap-x-6 gap-y-3 no-print ${className}`}>
      <p className="text-[15px] max-w-xl flex-1 min-w-[220px]">{PITCH}</p>
      <Link to="/contact" className="display text-[13px] bg-live px-4 py-2">Contact</Link>
    </div>
  );
}
