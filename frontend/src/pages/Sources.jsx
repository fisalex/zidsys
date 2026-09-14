import { useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchJSON } from "@/lib/api";
import { setMeta } from "@/lib/format";
import { PageHero } from "@/pages/Latest";
import { Loading } from "@/components/States";
import { ShieldCheck, ExternalLink, CheckCircle2, XCircle } from "lucide-react";

export default function Sources() {
  useEffect(() => setMeta("Sources", "ZIDSYS aggregates and contextualizes information from credible scientific and technology sources."), []);
  const { data: sources, isLoading } = useQuery({ queryKey: ["sources"], queryFn: () => fetchJSON("/sources") });

  return (
    <div>
      <PageHero kicker="Sources" title="Credible by design" description="ZIDSYS aggregates and contextualizes information from established scientific and technology sources. We provide original summaries and always link back to the origin." />
      <div className="zid-container py-14">
        {isLoading ? <Loading /> : (
          <div className="grid gap-px overflow-hidden rounded-2xl border border-border bg-border sm:grid-cols-2 lg:grid-cols-3">
            {(sources || []).map((s) => (
              <div key={s.id} data-testid="source-card" className="flex flex-col gap-3 bg-card p-6">
                <div className="flex items-center justify-between">
                  <h3 className="font-display text-lg font-bold tracking-tight">{s.name}</h3>
                  {s.active ? (
                    <span className="inline-flex items-center gap-1 font-mono text-xs text-emerald-400"><CheckCircle2 className="h-3.5 w-3.5" />Active</span>
                  ) : (
                    <span className="inline-flex items-center gap-1 font-mono text-xs text-muted-foreground"><XCircle className="h-3.5 w-3.5" />Inactive</span>
                  )}
                </div>
                <span className="kicker text-primary">{s.category}</span>
                <div className="flex items-center gap-2">
                  <ShieldCheck className="h-4 w-4 text-muted-foreground" />
                  <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-border">
                    <div className="h-full rounded-full bg-primary/70" style={{ width: `${s.reliability_score}%` }} />
                  </div>
                  <span className="font-mono text-xs text-muted-foreground">{s.reliability_score}</span>
                </div>
                {s.website && (
                  <a href={s.website} target="_blank" rel="noopener noreferrer" className="mt-1 inline-flex items-center gap-1.5 text-sm text-foreground/80 transition-colors hover:text-primary">
                    Visit source <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                )}
              </div>
            ))}
          </div>
        )}
        <p className="mt-8 max-w-3xl text-sm leading-relaxed text-muted-foreground">
          Some sources are prepared in our architecture but not yet actively ingesting content. As ZIDSYS enables automatic ingestion, active sources will populate the platform with new discoveries — always with a clear link to the original research.
        </p>
      </div>
    </div>
  );
}
