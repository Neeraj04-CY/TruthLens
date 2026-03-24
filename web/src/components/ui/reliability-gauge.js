import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { motion } from "framer-motion";
export default function ReliabilityGauge({ score }) {
    const normalized = Math.max(0, Math.min(1, score));
    const color = normalized >= 0.75 ? "bg-emerald-400" : normalized >= 0.4 ? "bg-yellow-400" : "bg-red-400";
    return (_jsxs("div", { children: [_jsxs("div", { className: "mb-1 flex items-center justify-between text-sm text-white/70", children: [_jsx("span", { children: "Reliability Score" }), _jsx("span", { className: "font-semibold text-white", children: normalized.toFixed(2) })] }), _jsx("div", { className: "h-3 w-full overflow-hidden rounded-full bg-slate-800", children: _jsx(motion.div, { initial: { width: 0 }, animate: { width: `${Math.round(normalized * 100)}%` }, transition: { duration: 0.5, ease: "easeOut" }, className: `h-full ${color}` }) })] }));
}
