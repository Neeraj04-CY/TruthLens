import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { FileText } from "lucide-react";
import { DashboardCard, CardTitle, CardValue } from "./ui/cards";
export default function SummaryCard({ summary }) {
    return (_jsxs(DashboardCard, { children: [_jsxs("div", { className: "flex items-center gap-2", children: [_jsx(FileText, { className: "h-4 w-4 text-cyan-300" }), _jsx(CardTitle, { children: "System Insight" })] }), _jsx(CardValue, { children: summary })] }));
}
