import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { fetchJSON } from "@/lib/api";
import { setMeta, accentFor, articlePath } from "@/lib/format";
import { PageHero } from "@/pages/Latest";
import { Chip } from "@/pages/Discoveries";
import { Loading, Empty } from "@/components/States";
import { BookOpen, ArrowRight } from "lucide-react";

export default function Explained() {
  useEffect(() => setMeta("Science Explained", "Complex scientific subjects explained clearly, while retaining technical credibility."), []);
  const [active, setActive] = useState("");
  const { data: categories } = useQuery({ queryKey: ["categories"], queryFn: () => fetchJSON("/categories") });
  const { data, isLoading } = useQuery({
    queryKey: ["explained", active],
    queryFn: () => fetchJSON("/articles", { section: "explained", category: active || undefined, limit: 40 }),
  });
  const items = data?.items || [];

  return (
    <div>
      <PageHero kicker="Science Explained" title="Understand the science" description="Clear explanations of complex concepts — a simple version, the technical detail, and why it matters." />
      <div className="zid-container py-10">
        <div className="no-scrollbar mb-8 flex gap-2 overflow-x-auto pb-1">
          <Chip label="All areas" active={!active} onClick={() => setActive("")} />
          {(categories || []).map((c) => (
            <Chip key={c.slug} label={c.name} active={active === c.slug} onClick={() => setActive(c.slug)} />
          ))}
        </div>
        {isLoading ? <Loading /> : items.length === 0 ? <Empty label="No explainers in this area yet." /> : (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {items.map((a) => {
              const accent = accentFor(a.category_slug);
              return (
                <Link key={a.id} to={articlePath(a)} data-testid="explained-card" className="group flex flex-col gap-3 rounded-xl border border-border bg-card p-7 transition-all hover:-translate-y-0.5 hover:border-border/70">
                  <BookOpen className={`h-6 w-6 ${accent.text}`} />
                  <span className={`kicker ${accent.text}`}>{a.category_name}</span>
                  <h3 className="font-display text-xl font-semibold leading-snug tracking-tight group-hover:text-primary">{a.title}</h3>
                  <p className="text-sm leading-relaxed text-muted-foreground line-clamp-3">{a.summary}</p>
                  <span className="mt-2 inline-flex items-center gap-1 text-sm font-medium text-foreground group-hover:text-primary">
                    Read explainer <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
                  </span>
                </Link>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
