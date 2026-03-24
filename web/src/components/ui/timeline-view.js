import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
export default function TimelineView({ timeline }) {
    const events = timeline.filter((item) => !!item.subject && !!item.time && item.time.toLowerCase() !== "unspecified" && !!item.sentence);
    return (_jsxs("section", { className: "rounded-2xl border border-white/10 bg-white/[0.04] p-4 backdrop-blur-xl", children: [_jsx("h3", { className: "text-lg font-medium text-white/90", children: "Timeline Visualization Panel" }), events.length === 0 ? (_jsx("p", { className: "mt-3 text-sm text-white/70", children: "No timeline events extracted." })) : (_jsx("ul", { className: "mt-3 space-y-2", children: events.map((event, idx) => (_jsxs("li", { className: "rounded-xl border border-white/10 bg-black/20 p-3 text-sm text-white/75", children: [_jsx("p", { className: "text-xs uppercase text-cyan-300", children: event.time }), _jsx("p", { className: "mt-1", children: event.sentence })] }, `${event.sentence}-${idx}`))) }))] }));
}
