import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { CircleHelp } from "lucide-react";
import { DashboardCard, CardTitle } from "./ui/cards";
export default function QuestionsCard({ questions }) {
    return (_jsxs(DashboardCard, { children: [_jsxs("div", { className: "flex items-center gap-2", children: [_jsx(CircleHelp, { className: "h-4 w-4 text-cyan-300" }), _jsx(CardTitle, { children: "Suggested Questions" })] }), questions.length === 0 ? (_jsx("p", { className: "mt-3 text-sm text-slate-300", children: "No additional investigation questions generated." })) : (_jsx("ul", { className: "mt-3 list-disc space-y-1 pl-5 text-sm text-slate-200", children: questions.map((question) => (_jsx("li", { children: question }, question))) }))] }));
}
