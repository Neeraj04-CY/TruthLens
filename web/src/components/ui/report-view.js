import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import ConflictTypeSummary from "@/components/ui/conflict-type-summary";
import ConflictCards from "@/components/ui/conflict-cards";
import ContradictionGraphPanel from "@/components/ui/contradiction-graph-panel";
import DocumentViewPanel from "@/components/ui/document-view-panel";
import ReliabilityGauge from "@/components/ui/reliability-gauge";
import TimelineView from "@/components/ui/timeline-view";
export default function ReportView({ result }) {
    const onExport = () => {
        const blob = new Blob([result.truth_report || ""], { type: "text/plain;charset=utf-8" });
        const url = URL.createObjectURL(blob);
        const anchor = document.createElement("a");
        anchor.href = url;
        anchor.download = "truth_report.txt";
        anchor.click();
        URL.revokeObjectURL(url);
    };
    return (_jsxs("div", { className: "space-y-4", children: [_jsxs("section", { className: "rounded-2xl border border-white/10 bg-white/[0.04] p-4 backdrop-blur-xl", children: [_jsx("h2", { className: "text-xl font-semibold text-white", children: "Truth Report" }), _jsx("p", { className: "mt-1 text-sm text-white/70", children: result.presentation_summary }), _jsxs("div", { className: "mt-4 grid grid-cols-1 gap-4 md:grid-cols-2", children: [_jsxs("div", { className: "rounded-xl border border-white/10 bg-black/20 p-3", children: [_jsx("p", { className: "text-sm text-white/70", children: "Verdict" }), _jsx("p", { className: "text-lg font-semibold text-white", children: result.verdict })] }), _jsxs("div", { className: "rounded-xl border border-white/10 bg-black/20 p-3", children: [_jsx("p", { className: "text-sm text-white/70", children: "Most Likely Truth" }), _jsx("p", { className: "text-sm text-white/90", children: result.most_likely_truth })] })] }), _jsx("div", { className: "mt-4", children: _jsx(ReliabilityGauge, { score: result.reliability_score }) }), _jsx("button", { type: "button", onClick: onExport, className: "mt-4 rounded-xl border border-cyan-400/30 bg-cyan-500/10 px-4 py-2 text-sm text-cyan-200 transition hover:bg-cyan-500/20", children: "Export Report" }), _jsxs("div", { className: "mt-4 rounded-xl border border-white/10 bg-black/20 p-3", children: [_jsx("p", { className: "text-sm text-white/70", children: "Generated Truth Report" }), _jsx("pre", { className: "mt-2 max-h-64 overflow-auto whitespace-pre-wrap text-xs text-white/80", children: result.truth_report })] }), _jsxs("div", { className: "mt-4 rounded-xl border border-white/10 bg-black/20 p-3", children: [_jsx("p", { className: "text-sm text-white/70", children: "Suggested Questions" }), result.suggested_questions.length === 0 ? (_jsx("p", { className: "mt-2 text-xs text-white/60", children: "No suggested questions." })) : (_jsx("ul", { className: "mt-2 list-disc space-y-1 pl-5 text-xs text-white/80", children: result.suggested_questions.map((question) => (_jsx("li", { children: question }, question))) }))] })] }), _jsx(ConflictTypeSummary, { summary: result.conflict_types_summary }), _jsx(ConflictCards, { groupedConflicts: result.grouped_conflicts, summaryTable: result.conflict_summary_table }), _jsx(ContradictionGraphPanel, { graph: result.contradiction_graph }), _jsx(DocumentViewPanel, { documentStats: result.document_stats }), _jsx(TimelineView, { timeline: result.timeline || [] })] }));
}
