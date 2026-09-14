import { useEffect } from "react";
import { Link } from "react-router-dom";
import { setMeta } from "@/lib/format";
import { PageHero } from "@/pages/Latest";
import { Telescope, BookOpenCheck, ShieldCheck, Cpu, Radar, ArrowRight } from "lucide-react";

const PILLARS = [
  { Icon: Telescope, title: "Scientific discovery", desc: "We surface the findings that genuinely move a field forward — not noise." },
  { Icon: ShieldCheck, title: "Credible sources", desc: "Every summary links to established scientific and technology origins." },
  { Icon: BookOpenCheck, title: "Clear explanations", desc: "Complex science, translated without losing technical accuracy." },
  { Icon: Cpu, title: "Emerging technology", desc: "We trace how research becomes the tools that reshape the world." },
  { Icon: Radar, title: "Research trends", desc: "Our Science Radar tracks where scientific attention is accelerating." },
  { Icon: ShieldCheck, title: "Responsible AI curation", desc: "AI assists discovery and summarization — sources stay transparent." },
];

export default function About() {
  useEffect(() => setMeta("About", "ZIDSYS is a science and technology intelligence platform."), []);

  return (
    <div>
      <PageHero kicker="About" title="Science, made intelligible." />
      <div className="zid-container pb-14">
        <div className="max-w-3xl">
          <p className="text-lg leading-relaxed text-muted-foreground sm:text-xl">
            ZIDSYS is a science and technology intelligence platform designed to help people discover important scientific developments, understand their significance, and explore where research may lead next.
          </p>
          <p className="mt-6 text-base leading-relaxed text-muted-foreground">
            We don&apos;t reproduce papers or copy news. We provide original summaries, structured explanations and clear context — then send you to the original research. The platform structure stays stable while content flows in from credible sources, keeping ZIDSYS fast, current and low-maintenance.
          </p>
        </div>

        <div className="mt-14 grid gap-px overflow-hidden rounded-2xl border border-border bg-border sm:grid-cols-2 lg:grid-cols-3">
          {PILLARS.map(({ Icon, title, desc }) => (
            <div key={title} className="flex flex-col gap-3 bg-card p-7">
              <Icon className="h-6 w-6 text-primary" strokeWidth={1.7} />
              <h3 className="font-display text-lg font-semibold tracking-tight">{title}</h3>
              <p className="text-sm leading-relaxed text-muted-foreground">{desc}</p>
            </div>
          ))}
        </div>

        <div className="mt-14 rounded-2xl border border-border bg-card p-8 sm:p-12">
          <span className="kicker text-primary">Our promise</span>
          <h2 className="mt-3 max-w-2xl font-display text-2xl font-bold tracking-tight sm:text-3xl">
            Discover what changed. Understand why. See what&apos;s next.
          </h2>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link to="/discoveries" className="inline-flex items-center gap-2 rounded-full bg-primary px-6 py-3 text-sm font-semibold text-primary-foreground transition-transform hover:scale-[1.03]">
              Explore discoveries <ArrowRight className="h-4 w-4" />
            </Link>
            <Link to="/contact" className="inline-flex items-center gap-2 rounded-full border border-border px-6 py-3 text-sm font-semibold transition-colors hover:bg-accent">
              Get in touch
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
