import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
export default function ConflictTypeSummary({ summary }) {
    const rows = summary ?? [];
    return (_jsxs("section", { className: "rounded-2xl border border-white/10 bg-white/[0.04] p-4 backdrop-blur-xl", children: [_jsx("h3", { className: "text-lg font-medium text-white/90", children: "Conflict Types Summary" }), rows.length === 0 ? (_jsx("p", { className: "mt-3 text-sm text-white/70", children: "No conflict types recorded." })) : (_jsx("div", { className: "mt-3 flex flex-wrap gap-2", children: rows.map((row) => (_jsxs("span", { className: "rounded-full border border-cyan-400/30 bg-cyan-500/10 px-2 py-0.5 text-xs text-cyan-200", children: [row.type, ":", row.count] }, row.type))) }))] }));
}
