import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
export default function ContradictionGraphPanel({ graph }) {
    const nodes = graph ?? [];
    return (_jsxs("section", { className: "rounded-2xl border border-white/10 bg-white/[0.04] p-4 backdrop-blur-xl", children: [_jsx("h3", { className: "text-lg font-medium text-white/90", children: "Contradiction Graph" }), nodes.length === 0 ? (_jsx("p", { className: "mt-3 text-sm text-white/70", children: "No contradiction graph entries available." })) : (_jsx("div", { className: "mt-3 space-y-2", children: nodes.map((node, idx) => {
                    const values = node.statements.map((item) => item.value).filter(Boolean);
                    return (_jsxs("div", { className: "rounded-xl border border-white/10 bg-black/20 p-3", children: [_jsxs("p", { className: "text-xs uppercase tracking-[0.12em] text-cyan-300", children: [node.subject, " - ", node.attribute] }), _jsx("p", { className: "mt-1 text-sm text-white/85", children: values.join(" X ") || "No values" }), _jsx("p", { className: "mt-1 text-xs text-white/60", children: node.conflicts ? "Conflict detected" : "No conflict detected" })] }, `${node.subject}-${node.attribute}-${idx}`));
                }) }))] }));
}
