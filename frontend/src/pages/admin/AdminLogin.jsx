import { useEffect, useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { setMeta } from "@/lib/format";
import { Hexagon, Loader2, ArrowLeft } from "lucide-react";
import { toast } from "sonner";

export default function AdminLogin() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => setMeta("Admin Login", ""), []);
  useEffect(() => { if (user) navigate("/admin"); }, [user, navigate]);

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    const res = await login(email, password);
    setLoading(false);
    if (res.ok) { toast.success("Welcome back."); navigate("/admin"); }
    else setError(res.error);
  };

  return (
    <div className="grain relative flex min-h-screen items-center justify-center bg-background px-5">
      <div className="relative z-10 w-full max-w-md">
        <Link to="/" className="mb-8 inline-flex items-center gap-1 text-sm text-muted-foreground transition-colors hover:text-foreground">
          <ArrowLeft className="h-4 w-4" /> Back to ZIDSYS
        </Link>
        <div className="rounded-2xl border border-border bg-card p-8">
          <div className="flex items-center gap-2">
            <Hexagon className="h-6 w-6 text-primary" strokeWidth={2.4} />
            <span className="font-display text-xl font-extrabold tracking-tight">ZIDSYS</span>
          </div>
          <h1 className="mt-6 font-display text-2xl font-bold tracking-tight">Admin access</h1>
          <p className="mt-1 text-sm text-muted-foreground">Sign in to manage the platform.</p>

          <form onSubmit={submit} className="mt-8 space-y-4">
            <div>
              <label className="kicker mb-2 block text-muted-foreground">Email</label>
              <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} data-testid="admin-email-input"
                     className="h-11 w-full rounded-lg border border-border bg-background px-4 text-sm outline-none focus:border-primary" placeholder="admin@zidsys.me" />
            </div>
            <div>
              <label className="kicker mb-2 block text-muted-foreground">Password</label>
              <input type="password" required value={password} onChange={(e) => setPassword(e.target.value)} data-testid="admin-password-input"
                     className="h-11 w-full rounded-lg border border-border bg-background px-4 text-sm outline-none focus:border-primary" placeholder="••••••••" />
            </div>
            {error && <p data-testid="admin-login-error" className="text-sm text-destructive">{error}</p>}
            <button type="submit" disabled={loading} data-testid="admin-login-button"
                    className="inline-flex h-11 w-full items-center justify-center gap-2 rounded-lg bg-primary text-sm font-semibold text-primary-foreground transition-transform hover:scale-[1.01] disabled:opacity-60">
              {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : "Sign in"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
