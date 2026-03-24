import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { motion } from "framer-motion";
import { Gauge } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";
function barColor(score) {
    if (score >= 0.75) {
        return "bg-emerald-400";
    }
    if (score >= 0.4) {
        return "bg-yellow-400";
    }
    return "bg-red-400";
}
export default function ReliabilityScoreCard({ score }) {
    const normalized = Math.max(0, Math.min(1, score));
    return (_jsxs(DashboardCard, { children: [_jsx(CardTitle, { className: "text-lg font-medium normal-case tracking-normal text-white/90", children: "Reliability Score" }), _jsxs("div", { className: "mt-4 flex items-center justify-between text-sm text-white/70", children: [_jsxs("span", { className: "inline-flex items-center gap-2", children: [_jsx(Gauge, { className: "h-4 w-4 text-cyan-300" }), "Score"] }), _jsx("span", { className: "font-semibold text-white", children: normalized.toFixed(2) })] }), _jsx("div", { className: "mt-3 h-3 w-full overflow-hidden rounded-full bg-slate-800", children: _jsx(motion.div, { initial: { width: 0 }, animate: { width: `${Math.round(normalized * 100)}%` }, transition: { duration: 0.6, ease: "easeOut" }, className: `h-full ${barColor(normalized)}` }) })] }));
}
