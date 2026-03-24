import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
export default function ConflictCards({ groupedConflicts, summaryTable }) {
    const filteredSummary = summaryTable.filter((row) => {
        const attr = row.attribute.toLowerCase();
        return attr !== "unspecified" && attr !== "unknown";
    });
    const filteredGroups = groupedConflicts.filter((group) => {
        const attr = group.attribute.toLowerCase();
        return attr !== "unspecified" && attr !== "unknown";
    });
    return (_jsxs("section", { className: "space-y-3 rounded-2xl border border-white/10 bg-white/[0.04] p-4 backdrop-blur-xl", children: [_jsx("h3", { className: "text-lg font-medium text-white/90", children: "Conflict Visualization Panel" }), _jsx("div", { className: "flex flex-wrap gap-2", children: filteredSummary.map((row) => (_jsxs("span", { className: "rounded-full border border-cyan-400/30 bg-cyan-500/10 px-2 py-0.5 text-xs text-cyan-200", children: [row.attribute, ":", row.conflicts] }, row.attribute))) }), _jsx("div", { className: "space-y-2", children: filteredGroups.map((group, index) => (_jsxs("div", { className: "rounded-xl border border-white/10 bg-black/20 p-3", children: [_jsx("p", { className: "text-sm font-semibold uppercase text-cyan-300", children: group.group }), _jsx("ul", { className: "mt-2 list-disc space-y-1 pl-5 text-sm text-white/75", children: group.statements.map((statement) => (_jsx("li", { children: statement }, statement))) })] }, `${group.group}-${index}`))) })] }));
}
