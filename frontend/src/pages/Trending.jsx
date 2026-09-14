import { useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchJSON } from "@/lib/api";
import { setMeta } from "@/lib/format";
import { PageHero } from "@/pages/Latest";
import { Loading } from "@/components/States";
import { TrendingUp, TrendingDown, Minus } from "lucide-react";

function Growth({ indicator, growth }) {
  const map = {
    up: { c: "text-emerald-400", Icon: TrendingUp, s: `+${growth}%` },
    down: { c: "text-rose-400", Icon: TrendingDown, s: `${growth}%` },
    flat: { c: "text-muted-foreground", Icon: Minus, s: `${growth}%` },
  };
  const { c, Icon, s } = map[indicator] || map.up;
  return <span className={`inline-flex items-center gap-1 font-mono text-sm ${c}`}><Icon className="h-4 w-4" />{s}</span>;
}

export default function Trending() {
  useEffect(() => setMeta("Science Radar", "Scientific topics gaining attention right now, ranked by activity and momentum."), []);
  const { data: trends, isLoading } = useQuery({ queryKey: ["trends"], queryFn: () => fetchJSON("/trends") });

  return (
    <div>
      <PageHero kicker="Science Radar" title="Trending in science" description="The topics gaining momentum across research and technology, ranked by a composite activity score." />
      <div className="zid-container py-14">
        {isLoading ? <Loading /> : (
          <div className="overflow-hidden rounded-2xl border border-border">
            <div className="hidden grid-cols-[auto_2fr_1fr_1fr_2fr] gap-4 border-b border-border bg-card px-6 py-4 md:grid">
              {["#", "Topic", "Trend score", "Recent articles", "Related discoveries"].map((h) => (
                <span key={h} className="kicker text-muted-foreground">{h}</span>
              ))}
            </div>
            <div className="divide-y divide-border">
              {(trends || []).map((t, i) => (
                <div key={t.id} data-testid="trend-row" className="grid grid-cols-1 gap-3 px-6 py-5 transition-colors hover:bg-accent/40 md:grid-cols-[auto_2fr_1fr_1fr_2fr] md:items-center md:gap-4">
                  <span className="font-mono text-sm text-muted-foreground md:w-8">{String(i + 1).padStart(2, "0")}</span>
                  <div>
                    <div className="flex items-center gap-3">
                      <span className="font-display text-lg font-semibold tracking-tight">{t.topic}</span>
                      <span className="md:hidden"><Growth indicator={t.indicator} growth={t.growth} /></span>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="h-1.5 w-24 overflow-hidden rounded-full bg-border">
                      <div className="h-full rounded-full bg-primary" style={{ width: `${t.trend_score}%` }} />
                    </div>
                    <span className="font-mono text-sm">{t.trend_score}</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="font-mono text-sm text-muted-foreground">{t.article_count}</span>
                    <span className="hidden md:inline"><Growth indicator={t.indicator} growth={t.growth} /></span>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {(t.related || []).map((r) => (
                      <span key={r} className="kicker rounded-full border border-border bg-card px-2.5 py-1 text-muted-foreground">{r}</span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
