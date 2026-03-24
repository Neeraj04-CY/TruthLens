import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { analyzeFiles } from "@/api";
import AnalysisDashboard from "@/components/ui/analysis-dashboard";
import FileUpload from "@/components/ui/file-upload";
export default function AnalyzePage() {
    const [mode, setMode] = useState("text");
    const [files, setFiles] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const navigate = useNavigate();
    const analyzeDisabled = useMemo(() => files.length === 0 || loading, [files.length, loading]);
    const onAnalyzeFiles = async () => {
        if (analyzeDisabled) {
            return;
        }
        setLoading(true);
        setError("");
        try {
            const result = await analyzeFiles(files);
            sessionStorage.setItem("truthlens_report", JSON.stringify(result));
            navigate("/report");
        }
        catch (err) {
            const message = err instanceof Error ? err.message : "Unknown error";
            setError(`File analysis failed: ${message}`);
        }
        finally {
            setLoading(false);
        }
    };
    return (_jsx("main", { className: "min-h-screen bg-slate-950 px-6 py-10 text-white", children: _jsxs("section", { className: "mx-auto max-w-7xl space-y-4", children: [_jsx("h1", { className: "text-4xl font-bold", children: "Truth Analysis Dashboard" }), _jsx("p", { className: "text-sm text-white/70", children: "Switch between text and document analysis modes at any time." }), _jsxs("div", { className: "inline-flex rounded-xl border border-white/10 bg-white/[0.03] p-1", children: [_jsx("button", { type: "button", onClick: () => setMode("text"), className: `rounded-lg px-4 py-2 text-sm transition ${mode === "text" ? "bg-cyan-500/20 text-cyan-200" : "text-white/70 hover:text-white"}`, children: "Text Input Mode" }), _jsx("button", { type: "button", onClick: () => setMode("files"), className: `rounded-lg px-4 py-2 text-sm transition ${mode === "files" ? "bg-cyan-500/20 text-cyan-200" : "text-white/70 hover:text-white"}`, children: "File Upload Mode" })] }), mode === "text" ? (_jsx(AnalysisDashboard, {})) : (_jsxs("section", { className: "max-w-5xl space-y-4 rounded-2xl border border-white/10 bg-white/[0.04] p-5", children: [_jsx("h2", { className: "text-xl font-semibold", children: "File Upload Analysis" }), _jsx("p", { className: "text-sm text-white/70", children: "Upload PDF, DOCX, or TXT files and run cross-document contradiction reasoning." }), _jsx(FileUpload, { files: files, onFilesChange: setFiles }), _jsx("button", { type: "button", onClick: onAnalyzeFiles, disabled: analyzeDisabled, className: "rounded-xl border border-cyan-400/40 bg-cyan-500/10 px-4 py-2 text-sm text-cyan-200 transition hover:bg-cyan-500/20 disabled:opacity-60", children: loading ? "Analyzing..." : "Analyze Files" }), error && _jsx("p", { className: "rounded-xl border border-red-500/30 bg-red-500/10 px-3 py-2 text-sm text-red-200", children: error })] }))] }) }));
}
