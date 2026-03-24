import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { motion } from "framer-motion";
import ConflictCard from "./ConflictCard";
import DecisionTraceCard from "./DecisionTraceCard";
import MetricsCard from "./MetricsCard";
import QuestionsCard from "./QuestionsCard";
import SummaryCard from "./SummaryCard";
import TruthCard from "./TruthCard";
import VerdictCard from "./VerdictCard";
export default function ResultPanel({ data }) {
    if (!data) {
        return (_jsx("div", { className: "rounded-2xl border border-dashed border-white/15 bg-black/20 p-6 text-sm text-slate-300", children: "Run analysis to populate the TruthLens intelligence dashboard." }));
    }
    if (data.error) {
        return (_jsx("div", { className: "rounded-2xl border border-rose-400/40 bg-rose-900/20 p-6 text-sm text-rose-200", children: data.presentation_summary }));
    }
    return (_jsxs(motion.div, { initial: { opacity: 0, y: 8 }, animate: { opacity: 1, y: 0 }, transition: { duration: 0.35, ease: "easeOut" }, className: "space-y-3", children: [_jsx(VerdictCard, { verdict: data.verdict, reliabilityScore: data.reliability_score }), _jsx(SummaryCard, { summary: data.presentation_summary }), _jsx(TruthCard, { topFact: data.top_fact, score: data.decision_trace.score }), _jsx(ConflictCard, { groupedConflicts: data.grouped_conflicts, summaryTable: data.conflict_summary_table }), _jsx(MetricsCard, { metrics: data.metrics }), _jsx(DecisionTraceCard, { decisionTrace: data.decision_trace }), _jsx(QuestionsCard, { questions: data.suggested_questions })] }));
}
