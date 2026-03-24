import type { AnalyzeFilesResponse } from "@/api";
import ConflictTypeSummary from "@/components/ui/conflict-type-summary";
import ConflictCards from "@/components/ui/conflict-cards";
import ContradictionGraphPanel from "@/components/ui/contradiction-graph-panel";
import DocumentViewPanel from "@/components/ui/document-view-panel";
import ReliabilityGauge from "@/components/ui/reliability-gauge";
import TimelineView from "@/components/ui/timeline-view";

type ReportViewProps = {
  result: AnalyzeFilesResponse;
};

export default function ReportView({ result }: ReportViewProps) {
  const onExport = () => {
    const blob = new Blob([result.truth_report || ""], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "truth_report.txt";
    anchor.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-4">
      <section className="rounded-2xl border border-white/10 bg-white/[0.04] p-4 backdrop-blur-xl">
        <h2 className="text-xl font-semibold text-white">Truth Report</h2>
        <p className="mt-1 text-sm text-white/70">{result.presentation_summary}</p>
        <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
          <div className="rounded-xl border border-white/10 bg-black/20 p-3">
            <p className="text-sm text-white/70">Verdict</p>
            <p className="text-lg font-semibold text-white">{result.verdict}</p>
          </div>
          <div className="rounded-xl border border-white/10 bg-black/20 p-3">
            <p className="text-sm text-white/70">Most Likely Truth</p>
            <p className="text-sm text-white/90">{result.most_likely_truth}</p>
          </div>
        </div>

        <div className="mt-4">
          <ReliabilityGauge score={result.reliability_score} />
        </div>

        <button
          type="button"
          onClick={onExport}
          className="mt-4 rounded-xl border border-cyan-400/30 bg-cyan-500/10 px-4 py-2 text-sm text-cyan-200 transition hover:bg-cyan-500/20"
        >
          Export Report
        </button>

        <div className="mt-4 rounded-xl border border-white/10 bg-black/20 p-3">
          <p className="text-sm text-white/70">Generated Truth Report</p>
          <pre className="mt-2 max-h-64 overflow-auto whitespace-pre-wrap text-xs text-white/80">{result.truth_report}</pre>
        </div>

        <div className="mt-4 rounded-xl border border-white/10 bg-black/20 p-3">
          <p className="text-sm text-white/70">Suggested Questions</p>
          {result.suggested_questions.length === 0 ? (
            <p className="mt-2 text-xs text-white/60">No suggested questions.</p>
          ) : (
            <ul className="mt-2 list-disc space-y-1 pl-5 text-xs text-white/80">
              {result.suggested_questions.map((question) => (
                <li key={question}>{question}</li>
              ))}
            </ul>
          )}
        </div>
      </section>

      <ConflictTypeSummary summary={result.conflict_types_summary} />
      <ConflictCards groupedConflicts={result.grouped_conflicts} summaryTable={result.conflict_summary_table} />
      <ContradictionGraphPanel graph={result.contradiction_graph} />
      <DocumentViewPanel documentStats={result.document_stats} />
      <TimelineView timeline={result.timeline || []} />
    </div>
  );
}
