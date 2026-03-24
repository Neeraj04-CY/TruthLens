import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { Activity } from "lucide-react";
import { DashboardCard, CardTitle } from "./ui/cards";
export default function MetricsCard({ metrics }) {
    const items = [
        { label: "Total Statements", value: metrics.total_statements },
        { label: "Attributes Detected", value: metrics.total_attributes_detected },
        { label: "Contradictions", value: metrics.contradictions },
        { label: "Average Confidence", value: metrics.avg_confidence.toFixed(2) },
        { label: "Most Conflicted Attribute", value: metrics.most_conflicted_attribute },
    ];
    return (_jsxs(DashboardCard, { children: [_jsxs("div", { className: "flex items-center gap-2", children: [_jsx(Activity, { className: "h-4 w-4 text-cyan-300" }), _jsx(CardTitle, { children: "Signal Metrics" })] }), _jsx("div", { className: "mt-3 grid gap-2 sm:grid-cols-2", children: items.map((item) => (_jsxs("div", { className: "rounded-xl border border-white/10 bg-black/20 p-2.5", children: [_jsx("p", { className: "text-[11px] uppercase tracking-[0.14em] text-slate-400", children: item.label }), _jsx("p", { className: "mt-1 text-sm font-semibold text-slate-100", children: item.value })] }, item.label))) })] }));
}
