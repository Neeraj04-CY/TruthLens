import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { BarChart3 } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";
export default function SignalMetricsCard({ metrics }) {
    const cards = [
        { label: "Extracted Facts Count", value: metrics.total_statements },
        { label: "Total Statements", value: metrics.total_statements },
        { label: "Attributes Detected", value: metrics.total_attributes_detected },
        { label: "Contradictions", value: metrics.contradictions },
        { label: "Average Confidence", value: metrics.avg_confidence.toFixed(2) },
        { label: "Most Conflicted Attribute", value: metrics.most_conflicted_attribute },
    ];
    return (_jsxs(DashboardCard, { children: [_jsxs("div", { className: "flex items-center gap-2", children: [_jsx(BarChart3, { className: "h-4 w-4 text-cyan-300" }), _jsx(CardTitle, { className: "text-lg font-medium normal-case tracking-normal text-white/90", children: "Signal Metrics" })] }), _jsx("div", { className: "mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2", children: cards.map((card) => (_jsxs("div", { className: "rounded-xl border border-white/10 bg-white/[0.03] p-3", children: [_jsx("p", { className: "text-[11px] uppercase tracking-[0.15em] text-white/50", children: card.label }), _jsx("p", { className: "mt-1 text-sm font-semibold text-white/90", children: card.value })] }, card.label))) })] }));
}
