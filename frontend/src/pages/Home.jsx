import { useEffect } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { fetchJSON } from "@/lib/api";
import { accentFor, timeAgo, articlePath, categoryIcon, setMeta } from "@/lib/format";
import { setSeo, setJsonLd, homeJsonLd } from "@/lib/seo";
import { SectionHeader } from "@/components/SectionHeader";
import { ArticleCard, ArticleRow, CategoryBadge } from "@/components/ArticleCard";
import { ScienceRadar } from "@/components/ScienceRadar";
import { Newsletter } from "@/components/Newsletter";
import { CardGridSkeleton } from "@/components/States";
import { ArrowRight, Clock, BookOpen, ArrowUpRight } from "lucide-react";

const FLOW = [
  { label: "Research", desc: "Peer-reviewed studies and preprints from labs worldwide." },
  { label: "Discovery", desc: "A finding that changes what we know or can do." },
  { label: "Technology", desc: "Principles engineered into working systems." },
  { label: "Application", desc: "Deployed tools that solve real problems." },
  { label: "Impact", desc: "Measurable change across science and society." },
];

export default function Home() {
  useEffect(() => {
    setSeo({ title: "", description: "ZIDSYS — discover important science, understand it quickly and explore what comes next.", path: "/" });
    setJsonLd(homeJsonLd());
  }, []);

  const { data: featured } = useQuery({ queryKey: ["featured"], queryFn: () => fetchJSON("/articles/featured") });
  const { data: latest } = useQuery({ queryKey: ["latest"], queryFn: () => fetchJSON("/articles", { section: "latest", limit: 7 }) });
  const { data: discoveries, isLoading: discLoading } = useQuery({ queryKey: ["disc-home"], queryFn: () => fetchJSON("/articles", { section: "discoveries", limit: 6 }) });
  const { data: explained } = useQuery({ queryKey: ["explained-home"], queryFn: () => fetchJSON("/articles", { section: "explained", limit: 5 }) });
  const { data: categories } = useQuery({ queryKey: ["categories"], queryFn: () => fetchJSON("/categories") });
  const { data: trends } = useQuery({ queryKey: ["trends"], queryFn: () => fetchJSON("/trends") });

  const latestItems = (latest?.items || []).filter((a) => a.slug !== featured?.slug);

  return (
    <div>
      {/* HERO */}
      <section className="zid-container pt-10 lg:pt-16">
        <div className="grid gap-10 lg:grid-cols-12 lg:gap-8">
          <div className="lg:col-span-8">
            {featured ? (
              <Link to={articlePath(featured)} data-testid="hero-article-card" className="group block">
                <div className="relative aspect-[16/10] overflow-hidden rounded-2xl border border-border bg-muted sm:aspect-[16/9]">
                  <img src={featured.image_url} alt={featured.title} className="img-cover transition-transform duration-1000 group-hover:scale-105" />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/20 to-transparent" />
                  <div className="absolute inset-x-0 bottom-0 p-6 sm:p-9">
                    <div className="flex items-center gap-3">
                      <CategoryBadge slug={featured.category_slug} name={featured.category_name} />
                      <span className="kicker text-white/70">Featured Discovery</span>
                    </div>
                    <h1 className="mt-4 max-w-3xl font-display text-3xl font-extrabold leading-[1.05] tracking-tight text-white sm:text-4xl lg:text-5xl">
                      {featured.title}
                    </h1>
                    <p className="mt-3 max-w-2xl text-sm text-white/75 sm:text-base line-clamp-2">{featured.summary}</p>
                    <div className="mt-5 flex flex-wrap items-center gap-4">
                      <span className="inline-flex items-center gap-2 rounded-full bg-white px-5 py-2.5 text-sm font-semibold text-black transition-transform group-hover:scale-[1.03]">
                        Explore discovery <ArrowRight className="h-4 w-4" />
                      </span>
                      <span className="font-mono text-xs text-white/60">
                        {featured.source_name} · {timeAgo(featured.published_at)} · {featured.reading_time} min
                      </span>
                    </div>
                  </div>
                </div>
              </Link>
            ) : (
              <div className="aspect-[16/9] animate-pulse rounded-2xl bg-muted" />
            )}
          </div>

          {/* Live wire */}
          <aside className="lg:col-span-4">
            <div className="flex h-full flex-col rounded-2xl border border-border bg-card p-6">
              <div className="flex items-center gap-2">
                <span className="relative flex h-2 w-2">
                  <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-primary opacity-75" />
                  <span className="relative inline-flex h-2 w-2 rounded-full bg-primary" />
                </span>
                <span className="kicker text-primary">Live Science Wire</span>
              </div>
              <div className="mt-2 flex-1 divide-y divide-border">
                {(latestItems.slice(0, 5)).map((a) => (
                  <Link key={a.id} to={articlePath(a)} className="group block py-3.5" data-testid="wire-item">
                    <span className={`kicker ${accentFor(a.category_slug).text}`}>{a.category_name}</span>
                    <p className="mt-1 font-display text-sm font-medium leading-snug tracking-tight line-clamp-2 group-hover:text-primary">
                      {a.title}
                    </p>
                    <span className="mt-1 block font-mono text-[0.65rem] text-muted-foreground">{timeAgo(a.published_at)} · {a.source_name}</span>
                  </Link>
                ))}
              </div>
              <Link to="/latest" className="mt-2 inline-flex items-center gap-1 pt-3 text-sm font-medium text-foreground hover:text-primary">
                All latest science <ArrowUpRight className="h-4 w-4" />
              </Link>
            </div>
          </aside>
        </div>
      </section>

      {/* LATEST DISCOVERIES */}
      <section className="zid-container mt-24">
        <SectionHeader kicker="Latest" title="Latest Discoveries" description="Fresh findings across every scientific frontier, distilled into intelligence you can read in minutes." to="/discoveries" />
        {discLoading ? <CardGridSkeleton /> : (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {(discoveries?.items || []).map((a) => <ArticleCard key={a.id} article={a} />)}
          </div>
        )}
      </section>

      {/* RADAR + EXPLAINED */}
      <section className="zid-container mt-24 grid gap-10 lg:grid-cols-12">
        <div className="lg:col-span-5">
          <SectionHeader kicker="Science Radar" title="Trending now" to="/trending" linkLabel="Full radar" />
          <div className="rounded-2xl border border-border bg-card p-6">
            <ScienceRadar trends={trends || []} compact />
          </div>
        </div>
        <div className="lg:col-span-7">
          <SectionHeader kicker="Science Explained" title="Complex science, made clear" to="/explained" linkLabel="All explainers" />
          <div className="grid gap-px overflow-hidden rounded-2xl border border-border bg-border sm:grid-cols-2">
            {(explained?.items || []).slice(0, 4).map((a) => (
              <Link key={a.id} to={articlePath(a)} className="group flex flex-col gap-2 bg-card p-6 transition-colors hover:bg-accent/40" data-testid="explained-card">
                <BookOpen className={`h-5 w-5 ${accentFor(a.category_slug).text}`} />
                <h3 className="font-display text-lg font-semibold leading-snug tracking-tight group-hover:text-primary">{a.title}</h3>
                <p className="text-sm text-muted-foreground line-clamp-2">{a.summary}</p>
                <span className="mt-1 inline-flex items-center gap-1 font-mono text-xs text-primary opacity-0 transition-opacity group-hover:opacity-100">
                  Read explainer <ArrowRight className="h-3 w-3" />
                </span>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* EXPLORE SCIENCE */}
      <section className="zid-container mt-24">
        <SectionHeader kicker="Explore Science" title="Every field, one platform" description="Browse the disciplines shaping the future. Each field is a living, database-driven collection." to="/topics" linkLabel="Topic explorer" />
        <div className="grid gap-px overflow-hidden rounded-2xl border border-border bg-border sm:grid-cols-2 lg:grid-cols-5">
          {(categories || []).map((c) => {
            const Icon = categoryIcon(c.slug);
            const accent = accentFor(c.slug);
            return (
              <Link key={c.slug} to={`/science/${c.slug}`} data-testid="explore-category-card" className="group flex flex-col gap-3 bg-card p-6 transition-colors hover:bg-accent/40">
                <Icon className={`h-6 w-6 ${accent.text}`} strokeWidth={1.8} />
                <div>
                  <h3 className="font-display text-base font-semibold tracking-tight group-hover:text-primary">{c.name}</h3>
                  <span className="mt-0.5 block font-mono text-xs text-muted-foreground">{c.article_count} articles</span>
                </div>
              </Link>
            );
          })}
        </div>
      </section>

      {/* FROM RESEARCH TO TECHNOLOGY */}
      <section className="zid-container mt-24">
        <SectionHeader kicker="The Pipeline" title="From research to technology" description="How a scientific finding travels from the lab bench to real-world impact." />
        <div className="grid gap-px overflow-hidden rounded-2xl border border-border bg-border md:grid-cols-5">
          {FLOW.map((step, i) => (
            <div key={step.label} className="relative bg-card p-6">
              <span className="font-mono text-xs text-primary">0{i + 1}</span>
              <h3 className="mt-2 font-display text-lg font-bold tracking-tight">{step.label}</h3>
              <p className="mt-2 text-sm leading-relaxed text-muted-foreground">{step.desc}</p>
              {i < FLOW.length - 1 && (
                <ArrowRight className="pulse-line absolute right-4 top-6 hidden h-4 w-4 text-primary md:block" />
              )}
            </div>
          ))}
        </div>
      </section>

      <Newsletter />
    </div>
  );
}
