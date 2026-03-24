import { Link } from "react-router-dom";
import type { AnalyzeFilesResponse } from "@/api";
import ReportView from "@/components/ui/report-view";

export default function ReportPage() {
  const raw = sessionStorage.getItem("truthlens_report");
  const result: AnalyzeFilesResponse | null = raw ? (JSON.parse(raw) as AnalyzeFilesResponse) : null;

  if (!result) {
    return (
      <main className="min-h-screen bg-slate-950 px-6 py-10 text-white">
        <section className="mx-auto max-w-5xl space-y-3 rounded-2xl border border-white/10 bg-white/[0.04] p-5">
          <h1 className="text-3xl font-bold">No Report Available</h1>
          <p className="text-sm text-white/70">Run file analysis first to generate a truth report.</p>
          <Link to="/upload" className="inline-block rounded-xl border border-cyan-400/40 bg-cyan-500/10 px-4 py-2 text-sm text-cyan-200">
            Go to Upload
          </Link>
        </section>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-slate-950 px-6 py-10 text-white">
      <section className="mx-auto max-w-6xl space-y-4">
        <h1 className="text-4xl font-bold">Truth Analysis Report</h1>
        <ReportView result={result} />
      </section>
    </main>
  );
}
