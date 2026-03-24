import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { FileText } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";
export default function SystemInsightCard({ summary }) {
    return (_jsxs(DashboardCard, { children: [_jsxs("div", { className: "flex items-center gap-2", children: [_jsx(FileText, { className: "h-4 w-4 text-cyan-300" }), _jsx(CardTitle, { className: "text-lg font-medium normal-case tracking-normal text-white/90", children: "System Insight" })] }), _jsx("p", { className: "mt-3 text-sm leading-relaxed text-white/70", children: summary })] }));
}
