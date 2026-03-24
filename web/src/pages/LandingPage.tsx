import { Link } from "react-router-dom";
import HeroSection from "@/components/ui/hero-section";

export default function LandingPage() {
  return (
    <main className="min-h-screen bg-slate-950 text-white">
      <HeroSection />
      <div className="mx-auto max-w-5xl px-6 pb-14 text-center">
        <div className="inline-flex gap-3">
          <Link to="/upload" className="rounded-xl border border-cyan-400/40 bg-cyan-500/10 px-4 py-2 text-sm text-cyan-200 hover:bg-cyan-500/20">
            Upload Files
          </Link>
          <Link to="/analyze" className="rounded-xl border border-white/20 bg-white/5 px-4 py-2 text-sm text-white/80 hover:bg-white/10">
            Analyze Text
          </Link>
        </div>
      </div>
    </main>
  );
}
