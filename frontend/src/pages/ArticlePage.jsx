import { useEffect } from "react";
import { useParams, Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { fetchJSON } from "@/lib/api";
import { setMeta, accentFor, timeAgo, articlePath } from "@/lib/format";
import { setSeo, setJsonLd, articleJsonLd } from "@/lib/seo";
import { CategoryBadge, ArticleCard } from "@/components/ArticleCard";
import { Loading, Empty } from "@/components/States";
import { Clock, Calendar, ExternalLink, ChevronLeft, Zap, AlertTriangle, FlaskConical, ArrowRight, Sparkles, Lightbulb } from "lucide-react";

const SECTIONS = (isExplained) => [
  { key: "what_happened", label: isExplained ? "In Simple Terms" : "What Happened", Icon: Sparkles },
  { key: "why_it_matters", label: "Why It Matters", Icon: Zap },
  { key: "the_science", label: isExplained ? "The Technical Detail" : "The Science", Icon: FlaskConical },
  { key: "what_comes_next", label: isExplained ? "Current State of Knowledge" : "What Comes Next", Icon: ArrowRight },
  { key: "limitations", label: isExplained ? "Open Questions" : "Limitations", Icon: AlertTriangle },
];

export default function ArticlePage() {
  const { slug } = useParams();
  const { data: article, isLoading, isError } = useQuery({ queryKey: ["article", slug], queryFn: () => fetchJSON(`/articles/${slug}`) });
  const { data: related } = useQuery({ queryKey: ["related", slug], queryFn: () => fetchJSON(`/articles/${slug}/related`), enabled: !!slug });

  useEffect(() => {
    if (article) {
      setSeo({
        title: article.title,
        description: article.summary,
        path: articlePath(article),
        image: article.image_url,
        type: "article",
      });
      setJsonLd(articleJsonLd(article));
    }
    window.scrollTo(0, 0);
  }, [article, slug]);

  if (isLoading) return <Loading />;
  if (isError || !article) return <div className="zid-container py-24"><Empty label="Article not found." /></div>;

  const accent = accentFor(article.category_slug);
  const content = article.content || {};

  return (
    <article>
      {/* Header */}
      <section className="zid-container pt-10">
        <Link to={article.is_explained ? "/explained" : "/discoveries"} className="mb-6 inline-flex items-center gap-1 text-sm text-muted-foreground transition-colors hover:text-foreground">
          <ChevronLeft className="h-4 w-4" /> {article.is_explained ? "Science Explained" : "Discoveries"}
        </Link>
        <div className="mx-auto max-w-3xl">
          <CategoryBadge slug={article.category_slug} name={article.category_name} />
          <h1 className="mt-4 font-display text-3xl font-extrabold leading-[1.1] tracking-tight sm:text-4xl lg:text-5xl">{article.title}</h1>
          <p className="mt-4 text-lg text-muted-foreground">{article.subtitle}</p>
          <div className="mt-6 flex flex-wrap items-center gap-x-5 gap-y-2 font-mono text-xs text-muted-foreground">
            <span className="inline-flex items-center gap-1.5"><Calendar className="h-3.5 w-3.5" />{new Date(article.published_at).toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" })}</span>
            <span className="inline-flex items-center gap-1.5"><Clock className="h-3.5 w-3.5" />{article.reading_time} min read</span>
            <span className={accent.text}>{article.source_name}</span>
            {article.authors?.length > 0 && <span>By {article.authors.join(", ")}</span>}
          </div>
        </div>
      </section>

      {/* Hero image */}
      <section className="zid-container mt-8">
        <div className="mx-auto max-w-5xl overflow-hidden rounded-2xl border border-border bg-muted">
          <img src={article.image_url} alt={article.title} className="w-full object-cover" />
        </div>
      </section>

      <div className="zid-container mt-12">
        <div className="mx-auto grid max-w-5xl gap-10 lg:grid-cols-[1fr_260px]">
          <div className="min-w-0">
            {/* TL;DR */}
            <div data-testid="article-tldr-section" className={`rounded-2xl border border-border bg-card p-6 sm:p-8`}>
              <div className="flex items-center gap-2">
                <Lightbulb className={`h-4 w-4 ${accent.text}`} />
                <span className="kicker text-primary">TL;DR</span>
              </div>
              <p className="mt-3 text-lg font-medium leading-relaxed">{article.tldr}</p>
            </div>

            {/* Sections */}
            <div className="mt-12 space-y-12">
              {SECTIONS(article.is_explained).map(({ key, label, Icon }) => (
                content[key] ? (
                  <section key={key}>
                    <div className="flex items-center gap-2.5">
                      <Icon className={`h-5 w-5 ${accent.text}`} />
                      <h2 className="font-display text-xl font-bold tracking-tight sm:text-2xl">{label}</h2>
                    </div>
                    <div className="article-prose mt-4"><p>{content[key]}</p></div>
                  </section>
                ) : null
              ))}
            </div>

            {/* Original source */}
            <div className="mt-14 rounded-2xl border border-border bg-card p-6 sm:p-8">
              <span className="kicker text-muted-foreground">Original Source</span>
              <div className="mt-3 flex flex-wrap items-center justify-between gap-4">
                <div>
                  <p className="font-display text-lg font-semibold">{article.source_name}</p>
                  <p className="mt-1 max-w-lg text-sm text-muted-foreground">
                    ZIDSYS provides an original summary and explanation. We do not reproduce source articles — read the full research at the source.
                  </p>
                </div>
                {article.source_url && (
                  <a href={article.source_url} target="_blank" rel="noopener noreferrer" data-testid="article-source-link"
                     className="inline-flex shrink-0 items-center gap-2 rounded-full bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground transition-transform hover:scale-[1.03]">
                    Read original research <ExternalLink className="h-4 w-4" />
                  </a>
                )}
              </div>
            </div>
          </div>

          {/* Sidebar: quick specs */}
          <aside className="lg:sticky lg:top-24 lg:h-fit">
            <div className="rounded-2xl border border-border bg-card p-6">
              <span className="kicker text-muted-foreground">Quick Specs</span>
              <dl className="mt-4 space-y-3 text-sm">
                <Spec label="Field" value={article.category_name} />
                <Spec label="Source" value={article.source_name} />
                <Spec label="Published" value={timeAgo(article.published_at)} />
                <Spec label="Read time" value={`${article.reading_time} min`} />
                <Spec label="Relevance" value={`${article.relevance_score}/100`} />
              </dl>
              {article.topics?.length > 0 && (
                <div className="mt-5 border-t border-border pt-4">
                  <span className="kicker text-muted-foreground">Topics</span>
                  <div className="mt-3 flex flex-wrap gap-2">
                    {article.topics.map((t) => (
                      <Link key={t} to={`/search?q=${encodeURIComponent(t)}`} className="kicker rounded-full border border-border px-2.5 py-1 text-muted-foreground transition-colors hover:text-primary">{t}</Link>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </aside>
        </div>

        {/* Related */}
        {related?.length > 0 && (
          <div className="mx-auto mt-20 max-w-5xl" data-testid="related-section">
            <span className="kicker text-primary">Connected by topic</span>
            <h2 className="mt-2 font-display text-2xl font-bold tracking-tight">Related Discoveries</h2>
            <p className="mt-2 text-sm text-muted-foreground">Research across fields that shares this story's topics.</p>
            <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {related.map((a) => (
                <div key={a.id} className="flex flex-col gap-2" data-testid={`related-item-${a.slug}`}>
                  <ArticleCard article={a} />
                  {(a.shared_topics?.length > 0 || a.cross_category) && (
                    <div className="flex flex-wrap items-center gap-1.5 px-1">
                      {a.cross_category && <span data-testid="related-cross-field-tag" className="kicker rounded-full bg-primary/10 px-2 py-0.5 text-primary">Cross-field</span>}
                      {a.shared_topics?.slice(0, 3).map((t) => (
                        <span key={t} data-testid="related-shared-topic" className="kicker rounded-full border border-border px-2 py-0.5 text-muted-foreground"># {t}</span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </article>
  );
}

function Spec({ label, value }) {
  return (
    <div className="flex items-center justify-between gap-3">
      <dt className="text-muted-foreground">{label}</dt>
      <dd className="text-right font-medium">{value}</dd>
    </div>
  );
}
