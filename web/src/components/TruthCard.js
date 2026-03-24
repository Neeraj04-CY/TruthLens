import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { Sparkles } from "lucide-react";
import { DashboardCard, CardTitle, CardValue } from "./ui/cards";
export default function TruthCard({ topFact, score }) {
    return (_jsxs(DashboardCard, { children: [_jsxs("div", { className: "flex items-center gap-2", children: [_jsx(Sparkles, { className: "h-4 w-4 text-cyan-300" }), _jsx(CardTitle, { children: "Most Likely Truth" })] }), _jsx(CardValue, { className: "font-medium", children: topFact || "Uncertain" }), _jsxs("p", { className: "mt-2 text-xs text-cyan-300", children: ["Confidence Score: ", score.toFixed(2)] })] }));
}
