import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { Link } from "react-router-dom";
import ReportView from "@/components/ui/report-view";
export default function ReportPage() {
    const raw = sessionStorage.getItem("truthlens_report");
    const result = raw ? JSON.parse(raw) : null;
    if (!result) {
        return (_jsx("main", { className: "min-h-screen bg-slate-950 px-6 py-10 text-white", children: _jsxs("section", { className: "mx-auto max-w-5xl space-y-3 rounded-2xl border border-white/10 bg-white/[0.04] p-5", children: [_jsx("h1", { className: "text-3xl font-bold", children: "No Report Available" }), _jsx("p", { className: "text-sm text-white/70", children: "Run file analysis first to generate a truth report." }), _jsx(Link, { to: "/upload", className: "inline-block rounded-xl border border-cyan-400/40 bg-cyan-500/10 px-4 py-2 text-sm text-cyan-200", children: "Go to Upload" })] }) }));
    }
    return (_jsx("main", { className: "min-h-screen bg-slate-950 px-6 py-10 text-white", children: _jsxs("section", { className: "mx-auto max-w-6xl space-y-4", children: [_jsx("h1", { className: "text-4xl font-bold", children: "Truth Analysis Report" }), _jsx(ReportView, { result: result })] }) }));
}
