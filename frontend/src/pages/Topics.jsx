import { useEffect } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { fetchJSON } from "@/lib/api";
import { setMeta, categoryIcon, accentFor } from "@/lib/format";
import { PageHero } from "@/pages/Latest";
import { Loading } from "@/components/States";
import { Hash } from "lucide-react";

export default function Topics() {
  useEffect(() => setMeta("Explore Science", "Explore every scientific field and topic tracked by ZIDSYS."), []);
  const { data: categories, isLoading } = useQuery({ queryKey: ["categories"], queryFn: () => fetchJSON("/categories") });
  const { data: topics } = useQuery({ queryKey: ["topics"], queryFn: () => fetchJSON("/topics") });

  return (
    <div>
      <PageHero kicker="Explore Science" title="Fields & topics" description="Ten scientific disciplines, one intelligence platform. Choose a field to dive in." />
      <div className="zid-container py-14">
        {isLoading ? <Loading /> : (
          <div className="grid gap-px overflow-hidden rounded-2xl border border-border bg-border sm:grid-cols-2 lg:grid-cols-3">
            {(categories || []).map((c) => {
              const Icon = categoryIcon(c.slug);
              const accent = accentFor(c.slug);
              return (
                <Link key={c.slug} to={`/science/${c.slug}`} data-testid="topic-category-card" className="group flex flex-col gap-4 bg-card p-8 transition-colors hover:bg-accent/40">
                  <div className="flex items-center justify-between">
                    <Icon className={`h-7 w-7 ${accent.text}`} strokeWidth={1.7} />
                    <span className="font-mono text-xs text-muted-foreground">{c.article_count} articles</span>
                  </div>
                  <div>
                    <h3 className="font-display text-xl font-bold tracking-tight group-hover:text-primary">{c.name}</h3>
                    <p className="mt-2 text-sm leading-relaxed text-muted-foreground line-clamp-2">{c.description}</p>
                  </div>
                </Link>
              );
            })}
          </div>
        )}

        <div className="mt-16">
          <span className="kicker text-primary">Topics</span>
          <h2 className="mt-2 font-display text-2xl font-bold tracking-tight sm:text-3xl">Tracked research topics</h2>
          <div className="mt-6 flex flex-wrap gap-3">
            {(topics || []).map((t) => (
              <Link key={t.id} to={`/search?q=${encodeURIComponent(t.name)}`} className="inline-flex items-center gap-1.5 rounded-full border border-border bg-card px-4 py-2 text-sm text-foreground/80 transition-colors hover:border-primary hover:text-primary">
                <Hash className="h-3.5 w-3.5 opacity-50" />{t.name}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
