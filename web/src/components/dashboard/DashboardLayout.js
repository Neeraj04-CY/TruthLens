import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import { Loader2 } from "lucide-react";
import { analyzeText, getDemoScenarios } from "@/api";
import DecisionTraceCard from "@/components/dashboard/DecisionTraceCard";
import DetectedContradictionsCard from "@/components/dashboard/DetectedContradictionsCard";
import ContradictionSummaryCard from "@/components/dashboard/ContradictionSummaryCard";
import DebugPanelCard from "@/components/dashboard/DebugPanelCard";
import InputPanel from "@/components/dashboard/InputPanel";
import MostReliableStatementCard from "@/components/dashboard/MostReliableStatementCard";
import ReliabilityScoreCard from "@/components/dashboard/ReliabilityScoreCard";
import SignalMetricsCard from "@/components/dashboard/SignalMetricsCard";
import SuggestedQuestionsCard from "@/components/dashboard/SuggestedQuestionsCard";
import SystemInsightCard from "@/components/dashboard/SystemInsightCard";
import TrustVerdictCard from "@/components/dashboard/TrustVerdictCard";
import { DashboardCard } from "@/components/ui/cards";
export default function DashboardLayout() {
    const [text, setText] = useState("");
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState("");
    const disabled = useMemo(() => text.trim().length === 0, [text]);
    const handleAnalyze = async () => {
        if (disabled) {
            return;
        }
        setLoading(true);
        setError("");
        try {
            const response = await analyzeText(text);
            setResult(response);
        }
        catch (err) {
            const message = err instanceof Error ? err.message : "Unknown error";
            setError(`Analysis failed: ${message}`);
            setResult(null);
        }
        finally {
            setLoading(false);
        }
    };
    const handleLoadDemo = async (scenario) => {
        setLoading(true);
        setError("");
        try {
            const demos = await getDemoScenarios();
            const keyMap = {
                clean: demos.clean_demo ?? demos.clean ?? "",
                location: demos.location_demo ?? demos.location ?? "",
                heavy_contradiction: demos.heavy_contradiction_demo ?? demos.heavy_contradiction ?? "",
            };
            setText(keyMap[scenario]);
            setResult(null);
        }
        catch (err) {
            const message = err instanceof Error ? err.message : "Unknown error";
            setError(`Failed to load demo: ${message}`);
        }
        finally {
            setLoading(false);
        }
    };
    const handleReset = () => {
        setText("");
        setResult(null);
        setError("");
    };
    return (_jsx("div", { className: "space-y-5", children: _jsxs("div", { className: "grid grid-cols-1 gap-4 xl:grid-cols-[360px_minmax(0,1fr)]", children: [_jsx(InputPanel, { text: text, loading: loading, disabled: disabled, onTextChange: setText, onAnalyze: handleAnalyze, onReset: handleReset, onLoadDemo: handleLoadDemo }), _jsxs("div", { className: "space-y-4", children: [loading && (_jsxs(motion.div, { initial: { opacity: 0, y: -6 }, animate: { opacity: 1, y: 0 }, className: "inline-flex items-center gap-2 rounded-xl border border-cyan-400/30 bg-cyan-500/10 px-3 py-2 text-sm text-cyan-200", children: [_jsx(Loader2, { className: "h-4 w-4 animate-spin" }), "Running consistency analysis..."] })), error && (_jsx(DashboardCard, { className: "border-red-500/30 bg-red-500/10 text-red-200", children: error })), !result && !loading && !error && (_jsx(DashboardCard, { className: "text-sm text-white/70", children: "Run a demo or paste statements to generate the TruthLens analysis dashboard." })), result && !result.error && (_jsxs("div", { className: "grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3", children: [_jsx(TrustVerdictCard, { verdict: result.verdict }), _jsx(ReliabilityScoreCard, { score: result.reliability_score }), _jsx(ContradictionSummaryCard, { metrics: result.metrics, conflictTypesSummary: result.conflict_types_summary }), _jsx(MostReliableStatementCard, { statement: result.top_fact, score: result.decision_trace.score }), _jsx(SystemInsightCard, { summary: result.metrics.contradictions > 0 && result.presentation_summary.toLowerCase().includes("no contradictions detected")
                                        ? "Contradictions were detected in the analyzed statements. Review conflict summary and debug panel for details."
                                        : result.presentation_summary }), _jsx(SignalMetricsCard, { metrics: result.metrics }), _jsx(DecisionTraceCard, { trace: result.decision_trace }), _jsx("div", { className: "md:col-span-2 xl:col-span-3", children: _jsx(DetectedContradictionsCard, { groupedConflicts: result.grouped_conflicts, summaryTable: result.conflict_summary_table }) }), _jsx("div", { className: "md:col-span-2 xl:col-span-3", children: _jsx(SuggestedQuestionsCard, { questions: result.suggested_questions }) }), _jsx("div", { className: "md:col-span-2 xl:col-span-3", children: _jsx(DebugPanelCard, { debugData: result.debug_data }) })] }))] })] }) }));
}
