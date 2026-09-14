import { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { Menu, Search, Sun, Moon, X, Hexagon, ArrowRight } from "lucide-react";
import { useTheme } from "@/context/ThemeContext";
import {
  Sheet, SheetContent, SheetTrigger, SheetClose,
} from "@/components/ui/sheet";

const NAV = [
  { label: "Home", to: "/", testid: "nav-link-home" },
  { label: "Latest", to: "/latest", testid: "nav-link-latest" },
  { label: "Discoveries", to: "/discoveries", testid: "nav-link-discoveries" },
  { label: "Explained", to: "/explained", testid: "nav-link-explained" },
  { label: "Trending", to: "/trending", testid: "nav-link-trending" },
  { label: "Topics", to: "/topics", testid: "nav-link-topics" },
];

const SECONDARY = [
  { label: "Sources", to: "/sources", testid: "nav-link-sources" },
  { label: "About", to: "/about", testid: "nav-link-about" },
  { label: "Contact", to: "/contact", testid: "nav-link-contact" },
];

export function Navbar() {
  const { theme, toggle } = useTheme();
  const navigate = useNavigate();
  const [searchOpen, setSearchOpen] = useState(false);
  const [q, setQ] = useState("");

  const submitSearch = (e) => {
    e.preventDefault();
    if (q.trim()) {
      navigate(`/search?q=${encodeURIComponent(q.trim())}`);
      setSearchOpen(false);
      setQ("");
    }
  };

  const linkClass = ({ isActive }) =>
    `kicker transition-colors hover:text-foreground ${isActive ? "text-foreground" : "text-muted-foreground"}`;

  return (
    <header className="sticky top-0 z-50 border-b border-border bg-background/70 backdrop-blur-xl">
      <div className="zid-container flex h-16 items-center justify-between gap-4">
        <Link to="/" data-testid="nav-logo" className="flex items-center gap-2 shrink-0">
          <Hexagon className="h-6 w-6 text-primary" strokeWidth={2.4} />
          <span className="font-display text-xl font-extrabold tracking-tight">ZIDSYS</span>
        </Link>

        <nav className="hidden items-center gap-7 lg:flex">
          {NAV.map((n) => (
            <NavLink key={n.to} to={n.to} end={n.to === "/"} data-testid={n.testid} className={linkClass}>
              {n.label}
            </NavLink>
          ))}
        </nav>

        <div className="flex items-center gap-1.5">
          {searchOpen ? (
            <form onSubmit={submitSearch} className="hidden items-center md:flex">
              <input
                autoFocus
                data-testid="search-input-field"
                value={q}
                onChange={(e) => setQ(e.target.value)}
                placeholder="Search science…"
                className="h-9 w-56 rounded-full border border-border bg-card px-4 text-sm outline-none focus:border-primary"
              />
              <button type="button" onClick={() => setSearchOpen(false)} className="ml-1 p-2 text-muted-foreground">
                <X className="h-4 w-4" />
              </button>
            </form>
          ) : (
            <button
              onClick={() => setSearchOpen(true)}
              data-testid="search-toggle-button"
              aria-label="Search"
              className="rounded-full p-2 text-muted-foreground transition-colors hover:bg-accent hover:text-foreground"
            >
              <Search className="h-[18px] w-[18px]" />
            </button>
          )}

          <button
            onClick={toggle}
            data-testid="theme-toggle-button"
            aria-label="Toggle theme"
            className="rounded-full p-2 text-muted-foreground transition-colors hover:bg-accent hover:text-foreground"
          >
            {theme === "dark" ? <Sun className="h-[18px] w-[18px]" /> : <Moon className="h-[18px] w-[18px]" />}
          </button>

          <div className="hidden items-center gap-4 pl-2 lg:flex">
            {SECONDARY.map((n) => (
              <NavLink key={n.to} to={n.to} data-testid={n.testid} className={linkClass}>
                {n.label}
              </NavLink>
            ))}
          </div>

          <Sheet>
            <SheetTrigger asChild>
              <button data-testid="mobile-menu-button" aria-label="Menu" className="rounded-full p-2 text-foreground lg:hidden">
                <Menu className="h-5 w-5" />
              </button>
            </SheetTrigger>
            <SheetContent side="right" className="w-[300px] border-border bg-background p-0">
              <div className="flex items-center gap-2 border-b border-border px-6 py-5">
                <Hexagon className="h-6 w-6 text-primary" strokeWidth={2.4} />
                <span className="font-display text-xl font-extrabold tracking-tight">ZIDSYS</span>
              </div>
              <div className="flex flex-col gap-1 p-4">
                {[...NAV, ...SECONDARY].map((n) => (
                  <SheetClose asChild key={n.to}>
                    <NavLink
                      to={n.to}
                      end={n.to === "/"}
                      data-testid={`mobile-${n.testid}`}
                      className={({ isActive }) =>
                        `flex items-center justify-between rounded-lg px-3 py-3 font-display text-base transition-colors ${isActive ? "bg-accent text-foreground" : "text-muted-foreground hover:bg-accent/60"}`}
                    >
                      {n.label}
                      <ArrowRight className="h-4 w-4 opacity-40" />
                    </NavLink>
                  </SheetClose>
                ))}
              </div>
            </SheetContent>
          </Sheet>
        </div>
      </div>
    </header>
  );
}
