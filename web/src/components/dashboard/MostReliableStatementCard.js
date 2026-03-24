import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { Sparkles } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";
export default function MostReliableStatementCard({ statement, score }) {
    return (_jsxs(DashboardCard, { className: "shadow-cyan-900/20", children: [_jsxs("div", { className: "flex items-center gap-2", children: [_jsx(Sparkles, { className: "h-4 w-4 text-cyan-300" }), _jsx(CardTitle, { className: "text-lg font-medium normal-case tracking-normal text-white/90", children: "Most Reliable Statement" })] }), _jsx("p", { className: "mt-3 text-sm text-white/85", children: statement || "Uncertain" }), _jsxs("p", { className: "mt-2 text-xs text-cyan-300", children: ["Confidence: ", score.toFixed(2)] })] }));
}
