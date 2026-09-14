import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { fetchJSON } from "@/lib/api";
import { setMeta } from "@/lib/format";
import { ArticleCard } from "@/components/ArticleCard";
import { Loading, Empty } from "@/components/States";
import { Search as SearchIcon } from "lucide-react";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";

export default function SearchPage() {
  const [params, setParams] = useSearchParams();
  const [q, setQ] = useState(params.get("q") || "");
  const [category, setCategory] = useState("all");
  const [source, setSource] = useState("all");

  useEffect(() => setMeta("Search", "Search across scientific discoveries, explainers, topics and sources."), []);
  useEffect(() => setQ(params.get("q") || ""), [params]);

  const { data: categories } = useQuery({ queryKey: ["categories"], queryFn: () => fetchJSON("/categories") });
  const { data: sources } = useQuery({ queryKey: ["sources"], queryFn: () => fetchJSON("/sources") });
  const query = params.get("q") || "";

  const { data, isLoading } = useQuery({
    queryKey: ["search", query, category, source],
    queryFn: () => fetchJSON("/search", {
      q: query,
      category: category !== "all" ? category : undefined,
      source: source !== "all" ? source : undefined,
    }),
    enabled: query.length > 0 || category !== "all" || source !== "all",
  });

  const submit = (e) => { e.preventDefault(); setParams(q ? { q } : {}); };
  const items = data?.items || [];

  return (
    <div>
      <section className="border-b border-border">
        <div className="zid-container py-14 lg:py-16">
          <span className="kicker text-primary">Search</span>
          <h1 className="mt-3 font-display text-4xl font-extrabold tracking-tight sm:text-5xl">Search ZIDSYS</h1>
          <form onSubmit={submit} className="mt-8 flex max-w-2xl items-center gap-3">
            <div className="relative flex-1">
              <SearchIcon className="absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <input
                data-testid="search-input-field"
                value={q}
                onChange={(e) => setQ(e.target.value)}
                placeholder="Search discoveries, topics, sources…"
                className="h-12 w-full rounded-full border border-border bg-card pl-11 pr-4 text-sm outline-none focus:border-primary"
              />
            </div>
            <button type="submit" data-testid="search-submit-button" className="h-12 rounded-full bg-primary px-6 text-sm font-semibold text-primary-foreground">Search</button>
          </form>
          <div className="mt-4 flex flex-wrap gap-3">
            <Select value={category} onValueChange={setCategory}>
              <SelectTrigger data-testid="search-filter-category" className="w-[180px] rounded-full"><SelectValue placeholder="Category" /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All categories</SelectItem>
                {(categories || []).map((c) => <SelectItem key={c.slug} value={c.slug}>{c.name}</SelectItem>)}
              </SelectContent>
            </Select>
            <Select value={source} onValueChange={setSource}>
              <SelectTrigger data-testid="search-filter-source" className="w-[180px] rounded-full"><SelectValue placeholder="Source" /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All sources</SelectItem>
                {(sources || []).map((s) => <SelectItem key={s.id} value={s.name}>{s.name}</SelectItem>)}
              </SelectContent>
            </Select>
          </div>
        </div>
      </section>

      <div className="zid-container py-14">
        {query && <p className="mb-6 font-mono text-sm text-muted-foreground">{data?.total ?? 0} results for “{query}”</p>}
        {isLoading ? <Loading label="Searching" /> :
          items.length === 0 ? <Empty label={query ? "No results found. Try a different query." : "Start typing to search science."} /> : (
            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {items.map((a) => <ArticleCard key={a.id} article={a} />)}
            </div>
          )}
      </div>
    </div>
  );
}
