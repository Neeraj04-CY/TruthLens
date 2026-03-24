import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { motion } from "framer-motion";
import { Gauge, ShieldAlert, ShieldCheck, ShieldQuestion } from "lucide-react";
import { DashboardCard, CardTitle, CardValue } from "./ui/cards";
function reliabilityColor(score) {
    if (score >= 0.75) {
        return "bg-emerald-400";
    }
    if (score >= 0.4) {
        return "bg-amber-400";
    }
    return "bg-rose-400";
}
function verdictIcon(verdict) {
    const lowered = verdict.toLowerCase();
    if (lowered.includes("high")) {
        return _jsx(ShieldCheck, { className: "h-4 w-4 text-emerald-300" });
    }
    if (lowered.includes("moderate")) {
        return _jsx(ShieldQuestion, { className: "h-4 w-4 text-amber-300" });
    }
    return _jsx(ShieldAlert, { className: "h-4 w-4 text-rose-300" });
}
export default function VerdictCard({ verdict, reliabilityScore }) {
    const score = Math.max(0, Math.min(1, reliabilityScore || 0));
    const blocks = `${"█".repeat(Math.round(score * 10))}${"░".repeat(10 - Math.round(score * 10))}`;
    return (_jsxs(DashboardCard, { children: [_jsxs("div", { className: "flex items-center justify-between", children: [_jsx(CardTitle, { children: "Trust Verdict" }), verdictIcon(verdict)] }), _jsx(CardValue, { className: "text-lg font-semibold text-slate-100", children: verdict }), _jsxs("div", { className: "mt-4", children: [_jsxs("div", { className: "mb-1 flex items-center justify-between text-xs text-slate-400", children: [_jsxs("span", { className: "inline-flex items-center gap-1", children: [_jsx(Gauge, { className: "h-3.5 w-3.5" }), "Reliability Score"] }), _jsx("span", { children: score.toFixed(2) })] }), _jsx("div", { className: "h-2.5 w-full overflow-hidden rounded-full bg-slate-700", children: _jsx(motion.div, { initial: { width: 0 }, animate: { width: `${Math.round(score * 100)}%` }, transition: { duration: 0.6, ease: "easeOut" }, className: `h-full ${reliabilityColor(score)}` }) }), _jsxs("p", { className: "mt-2 text-xs text-slate-300", children: ["[", blocks, "]"] })] })] }));
}
