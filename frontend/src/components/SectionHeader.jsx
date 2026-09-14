import { Link } from "react-router-dom";
import { ArrowUpRight } from "lucide-react";

export function SectionHeader({ kicker, title, description, to, linkLabel }) {
  return (
    <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
      <div className="max-w-2xl">
        {kicker && <span className="kicker text-primary">{kicker}</span>}
        <h2 className="mt-2 font-display text-2xl font-bold tracking-tight sm:text-3xl lg:text-4xl">{title}</h2>
        {description && <p className="mt-3 text-base text-muted-foreground">{description}</p>}
      </div>
      {to && (
        <Link
          to={to}
          className="group inline-flex items-center gap-1.5 text-sm font-medium text-foreground transition-colors hover:text-primary"
        >
          {linkLabel || "View all"}
          <ArrowUpRight className="h-4 w-4 transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
        </Link>
      )}
    </div>
  );
}
