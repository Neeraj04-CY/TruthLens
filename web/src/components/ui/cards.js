import { jsx as _jsx } from "react/jsx-runtime";
import { cn } from "../../lib/utils";
export function DashboardCard({ className, children }) {
    return (_jsx("article", { className: cn("rounded-2xl border border-white/10 bg-white/5 p-4 shadow-lg shadow-black/20 backdrop-blur-xl transition-all duration-300 hover:border-cyan-300/40 hover:shadow-cyan-900/20", className), children: children }));
}
export function CardTitle({ className, children }) {
    return (_jsx("h3", { className: cn("text-xs font-semibold uppercase tracking-[0.2em] text-slate-300", className), children: children }));
}
export function CardValue({ className, children }) {
    return _jsx("p", { className: cn("mt-2 text-sm text-slate-100", className), children: children });
}
