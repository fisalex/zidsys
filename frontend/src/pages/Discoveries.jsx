import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchJSON } from "@/lib/api";
import { setMeta } from "@/lib/format";
import { PageHero } from "@/pages/Latest";
import { ArticleCard } from "@/components/ArticleCard";
import { CardGridSkeleton, Empty } from "@/components/States";

export default function Discoveries() {
  useEffect(() => setMeta("Discoveries", "Browse the latest scientific discoveries across every field."), []);
  const [active, setActive] = useState("");
  const { data: categories } = useQuery({ queryKey: ["categories"], queryFn: () => fetchJSON("/categories") });
  const { data, isLoading } = useQuery({
    queryKey: ["discoveries", active],
    queryFn: () => fetchJSON("/articles", { section: "discoveries", category: active || undefined, limit: 30 }),
  });
  const items = data?.items || [];

  return (
    <div>
      <PageHero kicker="Discoveries" title="Latest Discoveries" description="Original summaries of significant scientific findings — the source is always one click away." />
      <div className="zid-container py-10">
        <div className="no-scrollbar mb-8 flex gap-2 overflow-x-auto pb-1">
          <Chip label="All fields" active={!active} onClick={() => setActive("")} />
          {(categories || []).map((c) => (
            <Chip key={c.slug} label={c.name} active={active === c.slug} onClick={() => setActive(c.slug)} testid="category-filter-button" />
          ))}
        </div>
        {isLoading ? <CardGridSkeleton count={9} /> : items.length === 0 ? <Empty label="No discoveries in this field yet." /> : (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {items.map((a) => <ArticleCard key={a.id} article={a} />)}
          </div>
        )}
      </div>
    </div>
  );
}

export function Chip({ label, active, onClick, testid }) {
  return (
    <button
      onClick={onClick}
      data-testid={testid}
      className={`kicker shrink-0 whitespace-nowrap rounded-full border px-4 py-2 transition-colors ${active ? "border-primary bg-primary text-primary-foreground" : "border-border bg-card text-muted-foreground hover:text-foreground"}`}
    >
      {label}
    </button>
  );
}
