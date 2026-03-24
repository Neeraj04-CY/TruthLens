import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { DashboardCard, CardTitle } from "@/components/ui/cards";
export default function DetectedContradictionsCard({ groupedConflicts, summaryTable }) {
    const filteredSummary = summaryTable.filter((row) => {
        const attr = row.attribute.toLowerCase();
        return attr !== "unspecified" && attr !== "unknown";
    });
    const filteredGroups = groupedConflicts.filter((group) => {
        const attr = group.attribute.toLowerCase();
        return attr !== "unspecified" && attr !== "unknown";
    });
    return (_jsxs(DashboardCard, { children: [_jsx(CardTitle, { className: "text-lg font-medium normal-case tracking-normal text-white/90", children: "Detected Contradictions" }), filteredSummary.length > 0 && (_jsx("div", { className: "mt-3 flex flex-wrap gap-2", children: filteredSummary.map((row) => (_jsxs("span", { className: "rounded-full border border-cyan-400/30 bg-cyan-500/10 px-2 py-0.5 text-xs text-cyan-200", children: [row.attribute, ":", row.conflicts] }, row.attribute))) })), filteredGroups.length === 0 ? (_jsx("p", { className: "mt-3 text-sm text-white/70", children: "No conflicts detected." })) : (_jsx("div", { className: "mt-3 space-y-3", children: filteredGroups.map((group, index) => (_jsxs("section", { className: "rounded-xl border border-white/10 bg-white/[0.03] p-3", children: [_jsx("p", { className: "text-sm font-semibold uppercase text-cyan-300", children: group.group }), _jsx("ul", { className: "mt-2 list-disc space-y-1 pl-5 text-sm text-white/75", children: group.statements.map((statement) => (_jsx("li", { children: statement }, statement))) })] }, `${group.group}-${index}`))) }))] }));
}
