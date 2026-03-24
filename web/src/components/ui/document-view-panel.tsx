import type { AnalyzeFilesResponse } from "@/api";

type DocumentViewPanelProps = {
  documentStats: AnalyzeFilesResponse["document_stats"];
};

export default function DocumentViewPanel({ documentStats }: DocumentViewPanelProps) {
  const rows = (documentStats ?? []).filter((row) => !!row.document);

  return (
    <section className="rounded-2xl border border-white/10 bg-white/[0.04] p-4 backdrop-blur-xl">
      <h3 className="text-lg font-medium text-white/90">Document View Panel</h3>
      {rows.length === 0 ? (
        <p className="mt-3 text-sm text-white/70">No per-document stats available.</p>
      ) : (
        <div className="mt-3 overflow-x-auto">
          <table className="min-w-full text-left text-sm text-white/80">
            <thead>
              <tr className="border-b border-white/10 text-xs uppercase tracking-[0.12em] text-white/50">
                <th className="px-3 py-2">Document Name</th>
                <th className="px-3 py-2">Extracted Facts</th>
                <th className="px-3 py-2">Contradictions</th>
                <th className="px-3 py-2">Reliability</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.document} className="border-b border-white/5">
                  <td className="px-3 py-2">{row.document}</td>
                  <td className="px-3 py-2">{row.facts}</td>
                  <td className="px-3 py-2">{row.contradictions}</td>
                  <td className="px-3 py-2">{row.reliability.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
