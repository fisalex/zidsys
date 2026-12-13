import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { api, fetchJSON } from "@/lib/api";
import { useAuth } from "@/context/AuthContext";
import { useTheme } from "@/context/ThemeContext";
import { setMeta, timeAgo } from "@/lib/format";
import { ArticleEditor } from "@/pages/admin/ArticleEditor";
import { toast } from "sonner";
import { Toaster } from "@/components/ui/sonner";
import {
  Hexagon, LayoutDashboard, FileText, Radio, FolderTree, Hash, TrendingUp,  Mail, MessageSquare, LogOut, ExternalLink, Sun, Moon, Star, Trash2, Eye, EyeOff,
  Power, CheckCircle2, Circle, RefreshCw, Play, Zap, AlertTriangle, Clock, Bot, Check, X, Pencil,
} from "lucide-react";

const NAV = [
  { key: "overview", label: "Overview", Icon: LayoutDashboard },
  { key: "ingestion", label: "Ingestion", Icon: RefreshCw },
  { key: "articles", label: "Articles", Icon: FileText },
  { key: "sources", label: "Sources", Icon: Radio },
  { key: "categories", label: "Categories", Icon: FolderTree },
  { key: "topics", label: "Topics", Icon: Hash },
  { key: "trends", label: "Trends", Icon: TrendingUp },
  { key: "newsletter", label: "Newsletter", Icon: Mail },
  { key: "messages", label: "Messages", Icon: MessageSquare },
];

export default function AdminDashboard() {
  const [tab, setTab] = useState("overview");
  const { user, logout } = useAuth();
  const { theme, toggle } = useTheme();
  useEffect(() => setMeta("Admin Dashboard", ""), []);

  return (
    <div className="flex min-h-screen bg-background">
      <Toaster position="top-center" richColors />
      {/* Sidebar */}
      <aside className="hidden w-64 shrink-0 flex-col border-r border-border bg-card lg:flex">
        <div className="flex items-center gap-2 border-b border-border px-6 py-5">
          <Hexagon className="h-6 w-6 text-primary" strokeWidth={2.4} />
          <span className="font-display text-lg font-extrabold tracking-tight">ZIDSYS</span>
          <span className="kicker ml-auto text-muted-foreground">Admin</span>
        </div>
        <nav className="flex-1 space-y-1 p-4">
          {NAV.map(({ key, label, Icon }) => (
            <button key={key} onClick={() => setTab(key)} data-testid={`admin-nav-${key}`}
              className={`flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${tab === key ? "bg-primary/10 text-primary" : "text-muted-foreground hover:bg-accent hover:text-foreground"}`}>
              <Icon className="h-4 w-4" />{label}
            </button>
          ))}
        </nav>
        <div className="space-y-1 border-t border-border p-4">
          <Link to="/" className="flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-muted-foreground hover:bg-accent hover:text-foreground"><ExternalLink className="h-4 w-4" />View site</Link>
          <button onClick={toggle} className="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-muted-foreground hover:bg-accent hover:text-foreground">
            {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}Theme
          </button>
          <button onClick={logout} data-testid="admin-logout-button" className="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-destructive hover:bg-destructive/10"><LogOut className="h-4 w-4" />Log out</button>
        </div>
      </aside>

      {/* Main */}
      <div className="flex-1 overflow-x-hidden">
        <header className="sticky top-0 z-20 flex items-center justify-between border-b border-border bg-background/80 px-6 py-4 backdrop-blur-xl">
          <h1 className="font-display text-xl font-bold capitalize tracking-tight">{tab}</h1>
          <span className="font-mono text-xs text-muted-foreground">{user?.email}</span>
        </header>
        {/* mobile tabs */}
        <div className="no-scrollbar flex gap-2 overflow-x-auto border-b border-border p-3 lg:hidden">
          {NAV.map(({ key, label }) => (
            <button key={key} onClick={() => setTab(key)} className={`kicker shrink-0 rounded-full border px-3 py-1.5 ${tab === key ? "border-primary bg-primary text-primary-foreground" : "border-border text-muted-foreground"}`}>{label}</button>
          ))}
        </div>
        <div className="p-6">
          {tab === "overview" && <Overview onGo={setTab} />}
          {tab === "ingestion" && <Ingestion />}
          {tab === "articles" && <Articles />}
          {tab === "sources" && <Sources />}
          {tab === "categories" && <SimpleList endpoint="/admin/categories" testid="categories" cols={["name", "slug"]} del={(x) => `/admin/categories/${x.slug}`} />}
          {tab === "topics" && <Topics />}
          {tab === "trends" && <Trends />}
          {tab === "newsletter" && <Newsletter />}
          {tab === "messages" && <Messages />}
        </div>
      </div>
    </div>
  );
}

function useList(key, url) {
  return useQuery({ queryKey: [key], queryFn: () => fetchJSON(url) });
}

function Overview({ onGo }) {
  const { data } = useQuery({ queryKey: ["admin-stats"], queryFn: () => fetchJSON("/admin/stats"), refetchInterval: 20000 });
  const cards = [
    ["Total articles", data?.total_articles], ["Articles today", data?.articles_today],
    ["Published", data?.published], ["Pending review", data?.pending_review],
    ["Auto-ingested", data?.auto_ingested], ["Active sources", data?.active_sources],
    ["Source errors", data?.source_errors], ["Rejected", data?.rejected],
    ["Trending topics", data?.trending_topics], ["Subscribers", data?.newsletter_subscribers],
    ["New messages", data?.new_messages], ["Contact messages", data?.contact_messages],
  ];
  const lastRun = data?.last_ingestion;
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-border bg-card p-5">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10 text-primary"><Bot className="h-5 w-5" /></div>
          <div>
            <p className="font-display text-sm font-semibold">Autonomous ingestion active</p>
            <p className="font-mono text-xs text-muted-foreground">
              Runs every 6 hours · {lastRun ? `last run created ${lastRun.created} articles` : "no runs yet"}
            </p>
          </div>
        </div>
        <div className="flex gap-2">
          {(data?.pending_review > 0) && (
            <button onClick={() => onGo("articles")} className="inline-flex items-center gap-2 rounded-lg border border-amber-500/40 bg-amber-500/10 px-4 py-2 text-sm font-medium text-amber-500">
              <AlertTriangle className="h-4 w-4" />{data.pending_review} awaiting review
            </button>
          )}
          <button onClick={() => onGo("ingestion")} className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground">
            <RefreshCw className="h-4 w-4" />Ingestion
          </button>
        </div>
      </div>
      <div data-testid="admin-dashboard-stats" className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {cards.map(([label, value]) => (
          <div key={label} className="rounded-xl border border-border bg-card p-5">
            <span className="kicker text-muted-foreground">{label}</span>
            <p className="mt-2 font-display text-3xl font-extrabold tracking-tight">{value ?? "—"}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

function Ingestion() {
  const qc = useQueryClient();
  const [busy, setBusy] = useState(false);
  const { data: runs } = useQuery({ queryKey: ["ingest-runs"], queryFn: () => fetchJSON("/admin/ingest/runs"), refetchInterval: 8000 });
  const run = async () => {
    setBusy(true);
    try { const { data } = await api.post("/admin/ingest/run"); toast.success(data.message); }
    catch { toast.error("Could not start ingestion"); }
    finally { setBusy(false); setTimeout(() => qc.invalidateQueries({ queryKey: ["ingest-runs"] }), 3000); }
  };
  const [imgBusy, setImgBusy] = useState(false);
  const refreshImages = async () => {
    setImgBusy(true);
    try { const { data } = await api.post("/admin/images/refresh"); toast.success(data.message); qc.invalidateQueries(); }
    catch { toast.error("Could not refresh images"); } finally { setImgBusy(false); }
  };
  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-border bg-card p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="max-w-xl">
            <h2 className="flex items-center gap-2 font-display text-lg font-bold"><Zap className="h-5 w-5 text-primary" />Automated pipeline</h2>
            <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
              ZIDSYS fetches active RSS/API sources, deduplicates, classifies with Gemini 3 Flash, writes an original
              summary, and stores each item. Trusted sources auto-publish; others land in review. Runs automatically every 6 hours.
            </p>
          </div>
          <button onClick={run} disabled={busy} data-testid="admin-run-ingestion-button"
            className="inline-flex items-center gap-2 rounded-lg bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground disabled:opacity-60">
            {busy ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}Run ingestion now
          </button>
          <button onClick={refreshImages} disabled={imgBusy} data-testid="admin-refresh-images-button"
            className="inline-flex items-center gap-2 rounded-lg border border-border px-5 py-2.5 text-sm font-semibold disabled:opacity-60">
            <RefreshCw className={`h-4 w-4 ${imgBusy ? "animate-spin" : ""}`} />Re-pick smart images
          </button>
        </div>
      </div>

      <div>
        <h3 className="kicker mb-3 text-muted-foreground">Recent runs</h3>
        <div className="overflow-hidden rounded-xl border border-border">
          <div className="divide-y divide-border">
            {(runs || []).length === 0 && <p className="bg-card p-6 text-sm text-muted-foreground">No runs yet. Trigger one above.</p>}
            {(runs || []).map((r) => (
              <div key={r.id} data-testid="ingest-run-row" className="flex flex-wrap items-center gap-4 bg-card p-4">
                <span className={`kicker rounded-full border px-2.5 py-1 ${r.error_count ? "border-amber-500/40 text-amber-500" : "border-emerald-500/40 text-emerald-400"}`}>{r.trigger}</span>
                <span className="inline-flex items-center gap-1.5 font-mono text-xs text-muted-foreground"><Clock className="h-3.5 w-3.5" />{timeAgo(r.started_at)}</span>
                <span className="font-mono text-xs"><b className="text-emerald-400">{r.created}</b> created</span>
                <span className="font-mono text-xs text-muted-foreground">{r.skipped} skipped · {r.fetched} fetched · {r.sources_processed} sources</span>
                {r.error_count > 0 && <span className="inline-flex items-center gap-1 font-mono text-xs text-amber-500"><AlertTriangle className="h-3.5 w-3.5" />{r.error_count} issues</span>}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

function Articles() {
  const qc = useQueryClient();
  const [status, setStatus] = useState("");
  const [editing, setEditing] = useState(null);
  const { data: categories } = useQuery({ queryKey: ["admin-categories-list"], queryFn: () => fetchJSON("/admin/categories") });
  const { data } = useQuery({ queryKey: ["admin-articles", status], queryFn: () => fetchJSON("/admin/articles", status ? { status } : undefined) });
  const invalidate = () => { qc.invalidateQueries({ queryKey: ["admin-articles"] }); qc.invalidateQueries({ queryKey: ["admin-stats"] }); };
  const act = async (slug, action) => {
    try { await api.patch(`/admin/articles/${slug}/action?action=${action}`); toast.success(`Article ${action}ed`); invalidate(); }
    catch { toast.error("Action failed"); }
  };
  const del = async (slug) => {
    if (!window.confirm("Delete this article?")) return;
    try { await api.delete(`/admin/articles/${slug}`); toast.success("Deleted"); invalidate(); }
    catch { toast.error("Delete failed"); }
  };
  const badge = { published: "text-emerald-400", draft: "text-amber-400", rejected: "text-rose-400", pending: "text-blue-400" };
  const filters = [["", "All"], ["pending", "Pending review"], ["published", "Published"], ["rejected", "Rejected"]];
  return (
    <div>
      <div className="mb-4 flex flex-wrap gap-2">
        {filters.map(([val, label]) => (
          <button key={label} onClick={() => setStatus(val)} data-testid={`admin-filter-${val || "all"}`}
            className={`kicker rounded-full border px-3 py-1.5 ${status === val ? "border-primary bg-primary text-primary-foreground" : "border-border text-muted-foreground"}`}>{label}</button>
        ))}
      </div>
      <div className="overflow-hidden rounded-xl border border-border">
        <div className="divide-y divide-border">
          {(data || []).length === 0 && <p className="bg-card p-6 text-sm text-muted-foreground">No articles in this view.</p>}
          {(data || []).map((a) => (
            <div key={a.slug} data-testid="admin-article-row" className="flex flex-wrap items-center gap-3 bg-card p-4">
              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-center gap-2">
                  {a.is_featured && <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />}
                  <span className={`kicker ${badge[a.status] || "text-muted-foreground"}`}>{a.status}</span>
                  <span className="kicker text-muted-foreground">{a.category_name}</span>
                  {a.auto_ingested && <span className="kicker inline-flex items-center gap-1 rounded-full border border-primary/30 px-2 py-0.5 text-primary"><Bot className="h-3 w-3" />AI</span>}
                  {a.is_demo && <span className="kicker rounded-full border border-border px-2 py-0.5 text-muted-foreground">demo</span>}
                </div>
                <p className="mt-1 truncate font-display text-sm font-medium">{a.title}</p>
                {a.source_url && <a href={a.source_url} target="_blank" rel="noopener noreferrer" className="font-mono text-xs text-primary/70 hover:text-primary">{a.source_name} ↗</a>}
              </div>
              <div className="flex items-center gap-1">
                {a.status === "pending" && (
                  <>
                    <IconBtn title="Approve & publish" onClick={() => act(a.slug, "approve")}><Check className="h-4 w-4 text-emerald-400" /></IconBtn>
                    <IconBtn title="Reject" onClick={() => act(a.slug, "reject")}><X className="h-4 w-4 text-rose-400" /></IconBtn>
                  </>
                )}
                {a.status === "published" ? (
                  <IconBtn title="Unpublish" onClick={() => act(a.slug, "unpublish")}><EyeOff className="h-4 w-4" /></IconBtn>
                ) : a.status !== "pending" ? (
                  <IconBtn title="Publish" onClick={() => act(a.slug, "publish")}><Eye className="h-4 w-4" /></IconBtn>
                ) : null}
                <IconBtn title="Edit" onClick={() => setEditing(a)}><Pencil className="h-4 w-4" /></IconBtn>
                <IconBtn title="Feature" onClick={() => act(a.slug, "feature")}><Star className="h-4 w-4" /></IconBtn>
                <IconBtn title="Delete" danger onClick={() => del(a.slug)}><Trash2 className="h-4 w-4" /></IconBtn>
              </div>
            </div>
          ))}
        </div>
      </div>
      {editing && (
        <ArticleEditor article={editing} categories={categories || []} open={!!editing} onClose={() => setEditing(null)} />
      )}
    </div>
  );
}

function Sources() {
  const qc = useQueryClient();
  const { data } = useList("admin-sources", "/admin/sources");
  const toggle = async (id) => { try { await api.patch(`/admin/sources/${id}/toggle`); qc.invalidateQueries({ queryKey: ["admin-sources"] }); toast.success("Updated"); } catch { toast.error("Failed"); } };
  const autoPub = async (id) => { try { const { data } = await api.patch(`/admin/sources/${id}/auto-publish`); qc.invalidateQueries({ queryKey: ["admin-sources"] }); toast.success(data.auto_publish ? "Auto-publish on" : "Auto-publish off"); } catch { toast.error("Failed"); } };
  const del = async (id) => { if (!window.confirm("Delete source?")) return; try { await api.delete(`/admin/sources/${id}`); qc.invalidateQueries({ queryKey: ["admin-sources"] }); toast.success("Deleted"); } catch { toast.error("Failed"); } };
  return (
    <div className="overflow-hidden rounded-xl border border-border">
      <div className="divide-y divide-border">
        {(data || []).map((s) => (
          <div key={s.id} data-testid="admin-source-row" className="flex flex-wrap items-center gap-3 bg-card p-4">
            <div className="min-w-0 flex-1">
              <p className="font-display text-sm font-medium">{s.name}</p>
              <p className="truncate font-mono text-xs text-muted-foreground">{s.category} · reliability {s.reliability_score}{s.rss_url ? " · RSS" : ""}{s.last_error ? ` · ⚠ ${s.last_error.slice(0, 40)}` : ""}</p>
            </div>
            <button onClick={() => autoPub(s.id)} data-testid="source-autopublish-toggle"
              className={`kicker rounded-full border px-2.5 py-1 ${s.auto_publish ? "border-emerald-500/40 text-emerald-400" : "border-border text-muted-foreground"}`}>
              {s.auto_publish ? "auto-publish" : "review"}
            </button>
            <span className={`kicker ${s.active ? "text-emerald-400" : "text-muted-foreground"}`}>{s.active ? "Active" : "Inactive"}</span>
            <IconBtn title="Toggle active" onClick={() => toggle(s.id)}><Power className="h-4 w-4" /></IconBtn>
            <IconBtn title="Delete" danger onClick={() => del(s.id)}><Trash2 className="h-4 w-4" /></IconBtn>
          </div>
        ))}
      </div>
    </div>
  );
}

function SimpleList({ endpoint, testid, cols, del }) {
  const qc = useQueryClient();
  const { data } = useQuery({ queryKey: [testid], queryFn: () => fetchJSON(endpoint) });
  const remove = async (item) => { if (!window.confirm("Delete?")) return; try { await api.delete(del(item)); qc.invalidateQueries({ queryKey: [testid] }); toast.success("Deleted"); } catch { toast.error("Failed"); } };
  return (
    <div className="overflow-hidden rounded-xl border border-border">
      <div className="divide-y divide-border">
        {(data || []).map((item, i) => (
          <div key={i} className="flex items-center gap-4 bg-card p-4">
            {cols.map((c) => <span key={c} className={c === cols[0] ? "flex-1 font-display text-sm font-medium" : "font-mono text-xs text-muted-foreground"}>{item[c]}</span>)}
            <IconBtn title="Delete" danger onClick={() => remove(item)}><Trash2 className="h-4 w-4" /></IconBtn>
          </div>
        ))}
      </div>
    </div>
  );
}

function Topics() {
  const qc = useQueryClient();
  const { data } = useList("admin-topics", "/admin/topics");
  const [name, setName] = useState("");
  const add = async () => { if (!name.trim()) return; try { await api.post(`/admin/topics?name=${encodeURIComponent(name.trim())}`); setName(""); qc.invalidateQueries({ queryKey: ["admin-topics"] }); toast.success("Added"); } catch { toast.error("Failed"); } };
  const del = async (slug) => { try { await api.delete(`/admin/topics/${slug}`); qc.invalidateQueries({ queryKey: ["admin-topics"] }); toast.success("Deleted"); } catch { toast.error("Failed"); } };
  return (
    <div>
      <div className="mb-4 flex gap-2">
        <input value={name} onChange={(e) => setName(e.target.value)} placeholder="New topic name" className="h-10 flex-1 rounded-lg border border-border bg-card px-4 text-sm outline-none focus:border-primary" />
        <button onClick={add} className="h-10 rounded-lg bg-primary px-5 text-sm font-semibold text-primary-foreground">Add</button>
      </div>
      <div className="flex flex-wrap gap-2">
        {(data || []).map((t) => (
          <span key={t.id} className="inline-flex items-center gap-2 rounded-full border border-border bg-card px-3 py-1.5 text-sm">
            {t.name}
            <button onClick={() => del(t.slug)} className="text-muted-foreground hover:text-destructive"><Trash2 className="h-3.5 w-3.5" /></button>
          </span>
        ))}
      </div>
    </div>
  );
}

function Trends() {
  const qc = useQueryClient();
  const [busy, setBusy] = useState(false);
  const { data } = useList("admin-trends", "/admin/trends");
  const del = async (id) => { try { await api.delete(`/admin/trends/${id}`); qc.invalidateQueries({ queryKey: ["admin-trends"] }); toast.success("Deleted"); } catch { toast.error("Failed"); } };
  const recompute = async () => {
    setBusy(true);
    try { const { data } = await api.post("/admin/trends/recompute"); toast.success(data.message); qc.invalidateQueries({ queryKey: ["admin-trends"] }); }
    catch { toast.error("Failed"); } finally { setBusy(false); }
  };
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border bg-card p-4">
        <p className="text-sm text-muted-foreground">Trend scores are computed automatically from published-article activity after every ingestion run.</p>
        <button onClick={recompute} disabled={busy} data-testid="admin-recompute-trends-button"
          className="inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground disabled:opacity-60">
          {busy ? <RefreshCw className="h-4 w-4 animate-spin" /> : <RefreshCw className="h-4 w-4" />}Recompute now
        </button>
      </div>
      <div className="overflow-hidden rounded-xl border border-border">
        <div className="divide-y divide-border">
          {(data || []).map((t) => (
            <div key={t.id} className="flex items-center gap-4 bg-card p-4">
              <span className="w-8 font-mono text-xs text-muted-foreground">#{t.rank}</span>
              <span className="flex-1 font-display text-sm font-medium">{t.topic}</span>
              <span className="font-mono text-xs text-muted-foreground">score {t.trend_score} · {t.article_count} articles · {t.indicator}</span>
              <IconBtn title="Delete" danger onClick={() => del(t.id)}><Trash2 className="h-4 w-4" /></IconBtn>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function Newsletter() {
  const { data } = useList("admin-newsletter", "/admin/newsletter");
  return (
    <div className="overflow-hidden rounded-xl border border-border">
      <div className="divide-y divide-border">
        {(data || []).length === 0 && <p className="bg-card p-6 text-sm text-muted-foreground">No subscribers yet.</p>}
        {(data || []).map((s) => (
          <div key={s.id} className="flex items-center justify-between bg-card p-4">
            <span className="font-mono text-sm">{s.email}</span>
            <span className="flex items-center gap-3">
              <EmailBadge label="welcome" info={s.confirmation_email} testid={`subscriber-email-status-${s.id}`} />
              <span className="font-mono text-xs text-muted-foreground">{timeAgo(s.created_at)}</span>
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

function Messages() {
  const qc = useQueryClient();
  const { data } = useList("admin-messages", "/admin/contact-messages");
  const read = async (id) => { try { await api.patch(`/admin/contact-messages/${id}/read`); qc.invalidateQueries({ queryKey: ["admin-messages"] }); } catch {} };
  return (
    <div className="space-y-3">
      {(data || []).length === 0 && <p className="rounded-xl border border-border bg-card p-6 text-sm text-muted-foreground">No messages yet.</p>}
      {(data || []).map((m) => (
        <div key={m.id} className="rounded-xl border border-border bg-card p-5">
          <div className="flex flex-wrap items-center gap-2">
            {m.status === "new" ? <Circle className="h-3 w-3 fill-primary text-primary" /> : <CheckCircle2 className="h-3.5 w-3.5 text-muted-foreground" />}
            <span className="font-display text-sm font-semibold">{m.name}</span>
            <span className="font-mono text-xs text-primary">{m.email}</span>
            <span className="kicker rounded-full border border-border px-2 py-0.5 text-muted-foreground">{m.reason}</span>
            <span className="ml-auto font-mono text-xs text-muted-foreground">{timeAgo(m.created_at)}</span>
          </div>
          <p className="mt-3 text-sm leading-relaxed text-muted-foreground">{m.message}</p>
          <div className="mt-3 flex flex-wrap gap-2">
            <EmailBadge label="notified inbox" info={m.notification_email} testid={`message-notify-status-${m.id}`} />
            <EmailBadge label="auto-reply" info={m.autoreply_email} testid={`message-autoreply-status-${m.id}`} />
          </div>
          {m.status === "new" && <button onClick={() => read(m.id)} className="mt-3 text-xs font-medium text-primary">Mark as read</button>}
        </div>
      ))}
    </div>
  );
}

function EmailBadge({ label, info, testid }) {
  if (!info) return null;
  const tone = info.status === "sent" ? "text-emerald-500 border-emerald-500/40" : info.status === "failed" ? "text-rose-500 border-rose-500/40" : "text-muted-foreground border-border";
  return (
    <span data-testid={testid} title={info.error || ""} className={`kicker rounded-full border px-2 py-0.5 ${tone}`}>
      {label}: {info.status.replace(/_/g, " ")}
    </span>
  );
}

function IconBtn({ children, onClick, title, danger }) {
  return (
    <button onClick={onClick} title={title} className={`rounded-lg p-2 transition-colors ${danger ? "text-muted-foreground hover:bg-destructive/10 hover:text-destructive" : "text-muted-foreground hover:bg-accent hover:text-foreground"}`}>
      {children}
    </button>
  );
}
