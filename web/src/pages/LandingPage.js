import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { Link } from "react-router-dom";
import HeroSection from "@/components/ui/hero-section";
export default function LandingPage() {
    return (_jsxs("main", { className: "min-h-screen bg-slate-950 text-white", children: [_jsx(HeroSection, {}), _jsx("div", { className: "mx-auto max-w-5xl px-6 pb-14 text-center", children: _jsxs("div", { className: "inline-flex gap-3", children: [_jsx(Link, { to: "/upload", className: "rounded-xl border border-cyan-400/40 bg-cyan-500/10 px-4 py-2 text-sm text-cyan-200 hover:bg-cyan-500/20", children: "Upload Files" }), _jsx(Link, { to: "/analyze", className: "rounded-xl border border-white/20 bg-white/5 px-4 py-2 text-sm text-white/80 hover:bg-white/10", children: "Analyze Text" })] }) })] }));
}
