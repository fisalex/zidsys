import { Link } from "react-router-dom";
import { TrendingUp, TrendingDown, Minus } from "lucide-react";

function Indicator({ indicator, growth }) {
  if (indicator === "down")
    return (
      <span className="inline-flex items-center gap-1 font-mono text-xs text-rose-400">
        <TrendingDown className="h-3.5 w-3.5" />{growth}%
      </span>
    );
  if (indicator === "flat")
    return (
      <span className="inline-flex items-center gap-1 font-mono text-xs text-muted-foreground">
        <Minus className="h-3.5 w-3.5" />{growth}%
      </span>
    );
  return (
    <span className="inline-flex items-center gap-1 font-mono text-xs text-emerald-400">
      <TrendingUp className="h-3.5 w-3.5" />+{growth}%
    </span>
  );
}

export function ScienceRadar({ trends = [], compact = false }) {
  const list = compact ? trends.slice(0, 6) : trends;
  return (
    <div data-testid="science-radar-widget" className="divide-y divide-border">
      {list.map((t, i) => (
        <Link
          key={t.id}
          to={`/trending`}
          className="group flex items-center gap-4 py-3.5 transition-colors hover:bg-accent/40 -mx-2 px-2 rounded-lg"
          data-testid="radar-topic-row"
        >
          <span className="w-6 shrink-0 font-mono text-sm text-muted-foreground">
            {String(i + 1).padStart(2, "0")}
          </span>
          <div className="min-w-0 flex-1">
            <div className="flex items-center justify-between gap-2">
              <span className="truncate font-display text-sm font-medium tracking-tight group-hover:text-primary">
                {t.topic}
              </span>
              <Indicator indicator={t.indicator} growth={t.growth} />
            </div>
            {!compact && (
              <div className="mt-1.5 flex items-center gap-3">
                <div className="h-1 flex-1 overflow-hidden rounded-full bg-border">
                  <div className="h-full rounded-full bg-primary/70" style={{ width: `${t.trend_score}%` }} />
                </div>
                <span className="font-mono text-[0.65rem] text-muted-foreground">
                  {t.article_count} articles
                </span>
              </div>
            )}
          </div>
        </Link>
      ))}
    </div>
  );
}
