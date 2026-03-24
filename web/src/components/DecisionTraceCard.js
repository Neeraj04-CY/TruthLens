import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { Footprints } from "lucide-react";
import { DashboardCard, CardTitle } from "./ui/cards";
export default function DecisionTraceCard({ decisionTrace }) {
    return (_jsxs(DashboardCard, { children: [_jsxs("div", { className: "flex items-center gap-2", children: [_jsx(Footprints, { className: "h-4 w-4 text-cyan-300" }), _jsx(CardTitle, { children: "Decision Trace" })] }), _jsxs("div", { className: "mt-3 space-y-2 text-sm text-slate-200", children: [_jsxs("p", { children: [_jsx("span", { className: "text-slate-400", children: "Selected Statement: " }), decisionTrace.selected_statement] }), _jsxs("p", { children: [_jsx("span", { className: "text-slate-400", children: "Score: " }), decisionTrace.score.toFixed(2)] }), _jsxs("p", { children: [_jsx("span", { className: "text-slate-400", children: "Reason: " }), decisionTrace.reason] }), _jsxs("div", { children: [_jsx("p", { className: "text-slate-400", children: "Penalties:" }), _jsx("ul", { className: "mt-1 list-disc space-y-1 pl-5", children: decisionTrace.penalty_summary.map((penalty) => (_jsx("li", { children: penalty }, penalty))) })] })] })] }));
}
