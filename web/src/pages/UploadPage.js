import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { analyzeFiles } from "@/api";
import FileUpload from "@/components/ui/file-upload";
export default function UploadPage() {
    const [files, setFiles] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const navigate = useNavigate();
    const onAnalyzeFiles = async () => {
        if (files.length === 0) {
            setError("Please select at least one file.");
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
    return (_jsx("main", { className: "min-h-screen bg-slate-950 px-6 py-10 text-white", children: _jsxs("section", { className: "mx-auto max-w-5xl space-y-4", children: [_jsx("h1", { className: "text-4xl font-bold", children: "Upload Case Files" }), _jsx("p", { className: "text-sm text-white/70", children: "Upload PDF, DOCX, or TXT files to run semantic truth analysis." }), _jsxs("div", { className: "inline-flex rounded-xl border border-white/10 bg-white/[0.03] p-1", children: [_jsx("button", { type: "button", onClick: () => navigate("/analyze"), className: "rounded-lg px-4 py-2 text-sm text-white/70 transition hover:text-white", children: "Text Input Mode" }), _jsx("button", { type: "button", className: "rounded-lg bg-cyan-500/20 px-4 py-2 text-sm text-cyan-200", children: "File Upload Mode" })] }), _jsx(FileUpload, { files: files, onFilesChange: setFiles }), _jsx("div", { className: "flex gap-3", children: _jsx("button", { type: "button", onClick: onAnalyzeFiles, disabled: loading, className: "rounded-xl border border-cyan-400/40 bg-cyan-500/10 px-4 py-2 text-sm text-cyan-200 transition hover:bg-cyan-500/20 disabled:opacity-60", children: loading ? "Analyzing..." : "Analyze Files" }) }), error && _jsx("p", { className: "rounded-xl border border-red-500/30 bg-red-500/10 px-3 py-2 text-sm text-red-200", children: error })] }) }));
}
