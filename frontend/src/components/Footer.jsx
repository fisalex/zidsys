import { Link } from "react-router-dom";
import { Hexagon } from "lucide-react";

export function Footer() {
  return (
    <footer className="mt-24 border-t border-border">
      <div className="zid-container py-14">
        <div className="grid gap-10 md:grid-cols-[1.5fr_1fr_1fr_1fr]">
          <div>
            <Link to="/" className="flex items-center gap-2">
              <Hexagon className="h-6 w-6 text-primary" strokeWidth={2.4} />
              <span className="font-display text-xl font-extrabold tracking-tight">ZIDSYS</span>
            </Link>
            <p className="mt-4 max-w-xs text-sm leading-relaxed text-muted-foreground">
              Science &amp; Technology Intelligence. Discover what changed. Understand why. See what&apos;s next.
            </p>
            <p className="mt-4 text-xs font-mono text-muted-foreground">info@zidsys.me · zidsys.me</p>
          </div>

          <FooterCol title="Explore" links={[
            ["Latest", "/latest"], ["Discoveries", "/discoveries"],
            ["Explained", "/explained"], ["Trending", "/trending"], ["Topics", "/topics"],
          ]} />
          <FooterCol title="Platform" links={[
            ["Sources", "/sources"], ["About", "/about"], ["Contact", "/contact"], ["Search", "/search"],
          ]} />
          <FooterCol title="Science" links={[
            ["Physics", "/science/physics"], ["Space", "/science/space"],
            ["AI & Computing", "/science/ai"], ["Life Science", "/science/life-science"],
            ["Energy", "/science/energy"],
          ]} />
        </div>

        <div className="mt-12 flex flex-col items-start justify-between gap-3 border-t border-border pt-6 text-xs text-muted-foreground sm:flex-row sm:items-center">
          <span className="font-mono">© {new Date().getFullYear()} ZIDSYS. Responsible science aggregation.</span>
          <span className="font-mono">Original summaries · Sources always credited</span>
        </div>
      </div>
    </footer>
  );
}

function FooterCol({ title, links }) {
  return (
    <div>
      <h4 className="kicker text-muted-foreground">{title}</h4>
      <ul className="mt-4 space-y-2.5">
        {links.map(([label, to]) => (
          <li key={to}>
            <Link to={to} className="text-sm text-foreground/80 transition-colors hover:text-primary">
              {label}
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
