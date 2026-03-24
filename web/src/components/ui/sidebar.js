import { jsx as _jsx } from "react/jsx-runtime";
import { cn } from "../../lib/utils";
export function SidebarPanel({ className, children }) {
    return (_jsx("aside", { className: cn("rounded-2xl border border-white/10 bg-slate-950/55 p-4 shadow-xl shadow-black/30 backdrop-blur-xl", className), children: children }));
}
