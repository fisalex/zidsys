import { Link } from "react-router-dom";
import { accentFor, timeAgo, articlePath } from "@/lib/format";
import { Clock } from "lucide-react";

export function CategoryBadge({ slug, name, className = "" }) {
  const accent = accentFor(slug);
  return (
    <span
      className={`kicker inline-flex items-center rounded-full border px-2.5 py-1 ${accent.badge} ${className}`}
      data-testid="category-badge"
    >
      {name}
    </span>
  );
}

export function ArticleCard({ article, size = "md" }) {
  if (!article) return null;
  const accent = accentFor(article.category_slug);
  return (
    <Link
      to={articlePath(article)}
      data-testid="article-card"
      className="group flex h-full flex-col overflow-hidden rounded-xl border border-border bg-card transition-all duration-300 hover:border-border/80 hover:-translate-y-0.5"
    >
      <div className="relative aspect-[16/10] overflow-hidden bg-muted">
        <img
          src={article.image_url}
          alt={article.title}
          loading="lazy"
          className="img-cover transition-transform duration-700 group-hover:scale-105"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/50 via-transparent to-transparent" />
        <div className="absolute left-3 top-3">
          <CategoryBadge slug={article.category_slug} name={article.category_name} />
        </div>
      </div>
      <div className="flex flex-1 flex-col gap-3 p-5">
        <h3 className={`font-display font-semibold tracking-tight leading-snug ${size === "lg" ? "text-xl sm:text-2xl" : "text-lg"} group-hover:${accent.text.split(" ")[0]}`}>
          {article.title}
        </h3>
        <p className="line-clamp-2 text-sm leading-relaxed text-muted-foreground">{article.summary}</p>
        <div className="mt-auto flex flex-wrap items-center gap-x-3 gap-y-1 pt-2 text-xs text-muted-foreground font-mono">
          <span className={accent.text}>{article.source_name}</span>
          <span className="opacity-40">/</span>
          <span>{timeAgo(article.published_at)}</span>
          <span className="opacity-40">/</span>
          <span className="inline-flex items-center gap-1"><Clock className="h-3 w-3" />{article.reading_time} min</span>
        </div>
      </div>
    </Link>
  );
}

export function ArticleRow({ article }) {
  if (!article) return null;
  const accent = accentFor(article.category_slug);
  return (
    <Link
      to={articlePath(article)}
      data-testid="article-card"
      className="group flex items-start gap-4 border-b border-border py-4 transition-colors hover:bg-accent/40 -mx-3 px-3 rounded-lg"
    >
      <div className={`mt-1.5 h-2 w-2 shrink-0 rounded-full ${accent.dot}`} />
      <div className="min-w-0 flex-1">
        <span className={`kicker ${accent.text}`}>{article.category_name}</span>
        <h4 className="mt-1 font-display text-base font-medium leading-snug tracking-tight line-clamp-2">
          {article.title}
        </h4>
        <div className="mt-1 flex items-center gap-2 text-xs font-mono text-muted-foreground">
          <span>{article.source_name}</span>
          <span className="opacity-40">·</span>
          <span>{timeAgo(article.published_at)}</span>
        </div>
      </div>
    </Link>
  );
}
