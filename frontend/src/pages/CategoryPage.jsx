import { useEffect } from "react";
import { useParams, Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { fetchJSON } from "@/lib/api";
import { setMeta, categoryIcon, accentFor } from "@/lib/format";
import { setSeo, setJsonLd, categoryJsonLd } from "@/lib/seo";
import { ArticleCard } from "@/components/ArticleCard";
import { CardGridSkeleton, Empty } from "@/components/States";
import { ChevronLeft } from "lucide-react";

export default function CategoryPage() {
  const { slug } = useParams();
  const { data: category } = useQuery({ queryKey: ["category", slug], queryFn: () => fetchJSON(`/categories/${slug}`) });
  const { data, isLoading } = useQuery({ queryKey: ["cat-articles", slug], queryFn: () => fetchJSON("/articles", { category: slug, limit: 40 }) });
  const items = data?.items || [];

  useEffect(() => {
    if (category) {
      setSeo({ title: category.name, description: category.description, path: `/science/${slug}` });
      setJsonLd(categoryJsonLd(category));
    }
  }, [category, slug]);

  const Icon = categoryIcon(slug);
  const accent = accentFor(slug);

  return (
    <div>
      <section className="border-b border-border">
        <div className="zid-container py-14 lg:py-20">
          <Link to="/topics" className="mb-6 inline-flex items-center gap-1 text-sm text-muted-foreground transition-colors hover:text-foreground">
            <ChevronLeft className="h-4 w-4" /> All fields
          </Link>
          <div className="flex items-start gap-5">
            <div className={`flex h-16 w-16 shrink-0 items-center justify-center rounded-2xl border border-border bg-card ${accent.text}`}>
              <Icon className="h-8 w-8" strokeWidth={1.7} />
            </div>
            <div>
              <span className={`kicker ${accent.text}`}>Science / {category?.name || slug}</span>
              <h1 className="mt-2 font-display text-4xl font-extrabold tracking-tight sm:text-5xl">{category?.name || ""}</h1>
              <p className="mt-4 max-w-2xl text-base text-muted-foreground">{category?.description}</p>
            </div>
          </div>
        </div>
      </section>

      <div className="zid-container py-14">
        {isLoading ? <CardGridSkeleton count={9} /> : items.length === 0 ? <Empty label="No articles in this field yet." /> : (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {items.map((a) => <ArticleCard key={a.id} article={a} />)}
          </div>
        )}
      </div>
    </div>
  );
}
