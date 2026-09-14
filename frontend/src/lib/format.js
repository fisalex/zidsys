import {
  Atom, Cpu, Rocket, Cog, Layers, Zap, Dna, FlaskConical, Brain, Globe, Sparkles,
} from "lucide-react";

export const CATEGORY_ICONS = {
  physics: Atom,
  ai: Cpu,
  space: Rocket,
  engineering: Cog,
  materials: Layers,
  energy: Zap,
  "life-science": Dna,
  chemistry: FlaskConical,
  neuroscience: Brain,
  "earth-climate": Globe,
};

export function categoryIcon(slug) {
  return CATEGORY_ICONS[slug] || Sparkles;
}

// accent -> tailwind classes for badges / text / borders
export const ACCENTS = {
  cyan: { text: "text-cyan-500 dark:text-cyan-400", badge: "bg-cyan-500/10 text-cyan-600 dark:text-cyan-400 border-cyan-500/30", dot: "bg-cyan-400", glow: "shadow-[0_0_40px_-12px] shadow-cyan-500/40" },
  violet: { text: "text-violet-500 dark:text-violet-400", badge: "bg-violet-500/10 text-violet-600 dark:text-violet-400 border-violet-500/30", dot: "bg-violet-400", glow: "shadow-[0_0_40px_-12px] shadow-violet-500/40" },
  indigo: { text: "text-indigo-500 dark:text-indigo-400", badge: "bg-indigo-500/10 text-indigo-600 dark:text-indigo-400 border-indigo-500/30", dot: "bg-indigo-400", glow: "shadow-[0_0_40px_-12px] shadow-indigo-500/40" },
  teal: { text: "text-teal-500 dark:text-teal-400", badge: "bg-teal-500/10 text-teal-600 dark:text-teal-400 border-teal-500/30", dot: "bg-teal-400", glow: "shadow-[0_0_40px_-12px] shadow-teal-500/40" },
  blue: { text: "text-blue-500 dark:text-blue-400", badge: "bg-blue-500/10 text-blue-600 dark:text-blue-400 border-blue-500/30", dot: "bg-blue-400", glow: "shadow-[0_0_40px_-12px] shadow-blue-500/40" },
  amber: { text: "text-amber-500 dark:text-amber-400", badge: "bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/30", dot: "bg-amber-400", glow: "shadow-[0_0_40px_-12px] shadow-amber-500/40" },
  emerald: { text: "text-emerald-500 dark:text-emerald-400", badge: "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/30", dot: "bg-emerald-400", glow: "shadow-[0_0_40px_-12px] shadow-emerald-500/40" },
  rose: { text: "text-rose-500 dark:text-rose-400", badge: "bg-rose-500/10 text-rose-600 dark:text-rose-400 border-rose-500/30", dot: "bg-rose-400", glow: "shadow-[0_0_40px_-12px] shadow-rose-500/40" },
  pink: { text: "text-pink-500 dark:text-pink-400", badge: "bg-pink-500/10 text-pink-600 dark:text-pink-400 border-pink-500/30", dot: "bg-pink-400", glow: "shadow-[0_0_40px_-12px] shadow-pink-500/40" },
  green: { text: "text-green-500 dark:text-green-400", badge: "bg-green-500/10 text-green-600 dark:text-green-400 border-green-500/30", dot: "bg-green-400", glow: "shadow-[0_0_40px_-12px] shadow-green-500/40" },
};

const SLUG_ACCENT = {
  physics: "cyan", ai: "violet", space: "indigo", engineering: "teal", materials: "blue",
  energy: "amber", "life-science": "emerald", chemistry: "rose", neuroscience: "pink", "earth-climate": "green",
};

export function accentFor(slug) {
  return ACCENTS[SLUG_ACCENT[slug]] || ACCENTS.cyan;
}

export function timeAgo(iso) {
  if (!iso) return "";
  const then = new Date(iso).getTime();
  const diff = Math.max(0, Date.now() - then);
  const m = Math.floor(diff / 60000);
  if (m < 1) return "just now";
  if (m < 60) return `${m}m ago`;
  const h = Math.floor(m / 60);
  if (h < 24) return `${h}h ago`;
  const d = Math.floor(h / 24);
  if (d < 30) return `${d}d ago`;
  return new Date(iso).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
}

export function articlePath(a) {
  return a.is_explained ? `/explained/${a.slug}` : `/discoveries/${a.slug}`;
}

export function setMeta(title, description) {
  document.title = title ? `${title} — ZIDSYS` : "ZIDSYS — Science & Technology Intelligence";
  if (description) {
    let tag = document.querySelector('meta[name="description"]');
    if (!tag) {
      tag = document.createElement("meta");
      tag.setAttribute("name", "description");
      document.head.appendChild(tag);
    }
    tag.setAttribute("content", description);
  }
}
