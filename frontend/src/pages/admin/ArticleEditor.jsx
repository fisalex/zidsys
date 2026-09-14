import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { api, formatApiErrorDetail } from "@/lib/api";
import { toast } from "sonner";
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter, DialogDescription,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";
import { Loader2, Save, CheckCircle2, ExternalLink } from "lucide-react";

const SECTION_FIELDS = [
  ["what_happened", "What Happened"],
  ["why_it_matters", "Why It Matters"],
  ["the_science", "The Science"],
  ["what_comes_next", "What Comes Next"],
  ["limitations", "Limitations"],
];

export function ArticleEditor({ article, categories, open, onClose }) {
  const qc = useQueryClient();
  const c = article?.content || {};
  const [f, setF] = useState({
    title: article?.title || "",
    subtitle: article?.subtitle || "",
    tldr: article?.tldr || "",
    category_slug: article?.category_slug || (categories?.[0]?.slug || ""),
    status: article?.status || "draft",
    source_name: article?.source_name || "",
    source_url: article?.source_url || "",
    image_url: article?.image_url || "",
    authors: (article?.authors || []).join(", "),
    topics: (article?.topics || []).join(", "),
    reading_time: article?.reading_time || 4,
    is_featured: !!article?.is_featured,
    is_explained: !!article?.is_explained,
    what_happened: c.what_happened || "",
    why_it_matters: c.why_it_matters || "",
    the_science: c.the_science || "",
    what_comes_next: c.what_comes_next || "",
    limitations: c.limitations || "",
  });
  const [saving, setSaving] = useState(false);
  const set = (k) => (e) => setF({ ...f, [k]: e?.target ? e.target.value : e });

  const save = async (approve) => {
    setSaving(true);
    const cat = categories.find((x) => x.slug === f.category_slug);
    const payload = {
      title: f.title, subtitle: f.subtitle, summary: f.tldr, tldr: f.tldr,
      content: {
        what_happened: f.what_happened, why_it_matters: f.why_it_matters,
        the_science: f.the_science, what_comes_next: f.what_comes_next, limitations: f.limitations,
      },
      category_slug: f.category_slug, category_name: cat ? cat.name : "",
      source_name: f.source_name, source_url: f.source_url, image_url: f.image_url,
      authors: f.authors.split(",").map((s) => s.trim()).filter(Boolean),
      topics: f.topics.split(",").map((s) => s.trim()).filter(Boolean),
      reading_time: parseInt(f.reading_time, 10) || 4,
      status: approve ? "published" : f.status,
      is_featured: f.is_featured, is_explained: f.is_explained,
    };
    try {
      await api.put(`/admin/articles/${article.slug}`, payload);
      toast.success(approve ? "Approved & published" : "Article saved");
      qc.invalidateQueries({ queryKey: ["admin-articles"] });
      qc.invalidateQueries({ queryKey: ["admin-stats"] });
      onClose();
    } catch (e) {
      toast.error(formatApiErrorDetail(e.response?.data?.detail) || "Save failed");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Dialog open={open} onOpenChange={(o) => !o && onClose()}>
      <DialogContent className="max-h-[90vh] max-w-3xl overflow-y-auto" data-testid="article-editor-dialog">
        <DialogHeader>
          <DialogTitle className="font-display">Edit article</DialogTitle>
          <DialogDescription className="text-xs text-muted-foreground">
            Polish the AI-generated draft, then save or publish.
          </DialogDescription>
          {article?.source_url && (
            <a href={article.source_url} target="_blank" rel="noopener noreferrer" className="inline-flex w-fit items-center gap-1 font-mono text-xs text-primary">
              Original source <ExternalLink className="h-3 w-3" />
            </a>
          )}
        </DialogHeader>

        <div className="space-y-5 py-2">
          <Row label="Title"><Input value={f.title} onChange={set("title")} data-testid="editor-title" /></Row>
          <Row label="Subtitle / TL;DR"><Textarea rows={2} value={f.tldr} onChange={set("tldr")} data-testid="editor-tldr" /></Row>

          <div className="grid gap-4 sm:grid-cols-2">
            <Row label="Category">
              <Select value={f.category_slug} onValueChange={set("category_slug")}>
                <SelectTrigger data-testid="editor-category"><SelectValue /></SelectTrigger>
                <SelectContent>
                  {(categories || []).map((cc) => <SelectItem key={cc.slug} value={cc.slug}>{cc.name}</SelectItem>)}
                </SelectContent>
              </Select>
            </Row>
            <Row label="Status">
              <Select value={f.status} onValueChange={set("status")}>
                <SelectTrigger data-testid="editor-status"><SelectValue /></SelectTrigger>
                <SelectContent>
                  {["draft", "pending", "published", "rejected"].map((s) => <SelectItem key={s} value={s}>{s}</SelectItem>)}
                </SelectContent>
              </Select>
            </Row>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <Row label="Source name"><Input value={f.source_name} onChange={set("source_name")} /></Row>
            <Row label="Source URL"><Input value={f.source_url} onChange={set("source_url")} /></Row>
          </div>
          <Row label="Image URL"><Input value={f.image_url} onChange={set("image_url")} data-testid="editor-image" /></Row>
          <div className="grid gap-4 sm:grid-cols-3">
            <Row label="Authors (comma)"><Input value={f.authors} onChange={set("authors")} /></Row>
            <Row label="Topics (comma)"><Input value={f.topics} onChange={set("topics")} data-testid="editor-topics" /></Row>
            <Row label="Reading time (min)"><Input type="number" value={f.reading_time} onChange={set("reading_time")} /></Row>
          </div>

          <div className="flex gap-8">
            <label className="flex items-center gap-3 text-sm"><Switch checked={f.is_featured} onCheckedChange={set("is_featured")} data-testid="editor-featured" />Featured</label>
            <label className="flex items-center gap-3 text-sm"><Switch checked={f.is_explained} onCheckedChange={set("is_explained")} data-testid="editor-explained" />Explainer</label>
          </div>

          <div className="space-y-4 border-t border-border pt-4">
            {SECTION_FIELDS.map(([key, label]) => (
              <Row key={key} label={label}>
                <Textarea rows={3} value={f[key]} onChange={set(key)} data-testid={`editor-${key}`} />
              </Row>
            ))}
          </div>
        </div>

        <DialogFooter className="gap-2">
          <button onClick={() => save(false)} disabled={saving} data-testid="editor-save-button"
            className="inline-flex items-center justify-center gap-2 rounded-lg border border-border px-5 py-2.5 text-sm font-semibold transition-colors hover:bg-accent disabled:opacity-60">
            {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />}Save draft
          </button>
          <button onClick={() => save(true)} disabled={saving} data-testid="editor-approve-button"
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground disabled:opacity-60">
            <CheckCircle2 className="h-4 w-4" />Save &amp; publish
          </button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

function Row({ label, children }) {
  return (
    <div>
      <Label className="kicker mb-2 block text-muted-foreground">{label}</Label>
      {children}
    </div>
  );
}
