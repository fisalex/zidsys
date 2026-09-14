import { useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchJSON } from "@/lib/api";
import { setMeta, timeAgo } from "@/lib/format";
import { ArticleCard } from "@/components/ArticleCard";
import { CardGridSkeleton, Empty } from "@/components/States";

export function PageHero({ kicker, title, description }) {
  return (
    <section className="border-b border-border">
      <div className="zid-container py-14 lg:py-20">
        <span className="kicker text-primary">{kicker}</span>
        <h1 className="mt-3 max-w-4xl font-display text-4xl font-extrabold tracking-tight sm:text-5xl lg:text-6xl">{title}</h1>
        {description && <p className="mt-5 max-w-2xl text-base text-muted-foreground sm:text-lg">{description}</p>}
      </div>
    </section>
  );
}

export default function Latest() {
  useEffect(() => setMeta("Latest Science", "The latest scientific discoveries and technology developments, updated continuously."), []);
  const { data, isLoading } = useQuery({ queryKey: ["latest-page"], queryFn: () => fetchJSON("/articles", { section: "latest", limit: 24, sort: "published_at" }) });
  const items = data?.items || [];

  return (
    <div>
      <PageHero kicker="Live Feed" title="Latest Science" description="Every new discovery as it enters the ZIDSYS intelligence stream — newest first." />
      <div className="zid-container py-14">
        {isLoading ? <CardGridSkeleton count={9} /> : items.length === 0 ? <Empty /> : (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {items.map((a) => <ArticleCard key={a.id} article={a} />)}
          </div>
        )}
      </div>
    </div>
  );
}
