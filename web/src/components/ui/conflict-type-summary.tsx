import type { AnalyzeFilesResponse } from "@/api";

type ConflictTypeSummaryProps = {
  summary: AnalyzeFilesResponse["conflict_types_summary"];
};

export default function ConflictTypeSummary({ summary }: ConflictTypeSummaryProps) {
  const rows = summary ?? [];

  return (
    <section className="rounded-2xl border border-white/10 bg-white/[0.04] p-4 backdrop-blur-xl">
      <h3 className="text-lg font-medium text-white/90">Conflict Types Summary</h3>
      {rows.length === 0 ? (
        <p className="mt-3 text-sm text-white/70">No conflict types recorded.</p>
      ) : (
        <div className="mt-3 flex flex-wrap gap-2">
          {rows.map((row) => (
            <span key={row.type} className="rounded-full border border-cyan-400/30 bg-cyan-500/10 px-2 py-0.5 text-xs text-cyan-200">
              {row.type}:{row.count}
            </span>
          ))}
        </div>
      )}
    </section>
  );
}
