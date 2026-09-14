import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { Toaster } from "@/components/ui/sonner";

export function Layout({ children }) {
  return (
    <div className="grain relative flex min-h-screen flex-col">
      <Navbar />
      <main className="relative z-[2] flex-1">{children}</main>
      <Footer />
      <Toaster position="top-center" richColors />
    </div>
  );
}
