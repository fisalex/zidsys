import { useEffect, useState } from "react";
import { api, formatApiErrorDetail } from "@/lib/api";
import { setMeta } from "@/lib/format";
import { PageHero } from "@/pages/Latest";
import { toast } from "sonner";
import { Mail, Loader2, Send } from "lucide-react";
import {
  Select, SelectContent, SelectItem, SelectTrigger, SelectValue,
} from "@/components/ui/select";

const REASONS = [
  "General question", "Suggest a scientific source", "Report an error",
  "Partnership", "Advertising", "Technical issue", "Other",
];

export default function Contact() {
  useEffect(() => setMeta("Contact", "Get in touch with the ZIDSYS team at info@zidsys.me."), []);
  const [form, setForm] = useState({ name: "", email: "", reason: "General question", message: "", company: "" });
  const [loading, setLoading] = useState(false);

  const set = (k) => (e) => setForm({ ...form, [k]: e?.target ? e.target.value : e });

  const submit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const { data } = await api.post("/contact", form);
      toast.success(data.message);
      setForm({ name: "", email: "", reason: "General question", message: "", company: "" });
    } catch (err) {
      toast.error(formatApiErrorDetail(err.response?.data?.detail) || "Could not send message");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <PageHero kicker="Contact" title="Get in touch" description="Questions, suggestions or partnership ideas? We'd love to hear from you." />
      <div className="zid-container pb-16">
        <div className="grid gap-10 lg:grid-cols-[1fr_1.4fr]">
          <div>
            <div className="rounded-2xl border border-border bg-card p-7">
              <Mail className="h-6 w-6 text-primary" />
              <h3 className="mt-4 font-display text-lg font-semibold">Email us directly</h3>
              <a href="mailto:info@zidsys.me" className="mt-1 block font-mono text-sm text-primary">info@zidsys.me</a>
              <p className="mt-4 text-sm leading-relaxed text-muted-foreground">
                We read every message. For source suggestions, include a link and a short note on why it&apos;s credible.
              </p>
            </div>
          </div>

          <form onSubmit={submit} data-testid="contact-submit-form" className="rounded-2xl border border-border bg-card p-7 sm:p-9">
            {/* honeypot */}
            <input type="text" tabIndex={-1} autoComplete="off" value={form.company} onChange={set("company")} className="hidden" aria-hidden="true" />
            <div className="grid gap-5 sm:grid-cols-2">
              <Field label="Name">
                <input required value={form.name} onChange={set("name")} data-testid="contact-name-input" className={inputCls} placeholder="Your name" />
              </Field>
              <Field label="Email">
                <input required type="email" value={form.email} onChange={set("email")} data-testid="contact-email-input" className={inputCls} placeholder="you@email.com" />
              </Field>
            </div>
            <div className="mt-5">
              <Field label="Reason for contact">
                <Select value={form.reason} onValueChange={set("reason")}>
                  <SelectTrigger data-testid="contact-reason-select" className="h-11"><SelectValue /></SelectTrigger>
                  <SelectContent>
                    {REASONS.map((r) => <SelectItem key={r} value={r}>{r}</SelectItem>)}
                  </SelectContent>
                </Select>
              </Field>
            </div>
            <div className="mt-5">
              <Field label="Message">
                <textarea required rows={6} value={form.message} onChange={set("message")} data-testid="contact-message-input" className={`${inputCls} resize-none`} placeholder="How can we help?" />
              </Field>
            </div>
            <button type="submit" disabled={loading} data-testid="contact-send-button" className="mt-6 inline-flex h-12 items-center justify-center gap-2 rounded-full bg-primary px-8 text-sm font-semibold text-primary-foreground transition-transform hover:scale-[1.02] disabled:opacity-60">
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <>Send message <Send className="h-4 w-4" /></>}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

const inputCls = "w-full rounded-lg border border-border bg-background px-4 py-3 text-sm outline-none transition-colors focus:border-primary";

function Field({ label, children }) {
  return (
    <label className="block">
      <span className="kicker mb-2 block text-muted-foreground">{label}</span>
      {children}
    </label>
  );
}
