import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { Bug } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";
export default function DebugPanelCard({ debugData }) {
    const extractedFacts = (debugData?.extracted_facts ?? []).filter((fact) => {
        const subject = String(fact.subject ?? "").trim();
        const attribute = String(fact.attribute ?? "").trim().toLowerCase();
        const valueWords = String(fact.value ?? "").trim().split(/\s+/).filter(Boolean).length;
        const sentenceWords = String(fact.sentence ?? "").trim().split(/\s+/).filter(Boolean).length;
        if (!subject || !attribute || attribute === "unknown" || attribute === "unspecified") {
            return false;
        }
        if (valueWords < 3) {
            return false;
        }
        if (sentenceWords < 5) {
            return false;
        }
        return true;
    });
    const normalized = debugData?.normalized_attributes ?? [];
    const conflicts = debugData?.detected_conflicts ?? [];
    return (_jsxs(DashboardCard, { children: [_jsxs("div", { className: "flex items-center gap-2", children: [_jsx(Bug, { className: "h-4 w-4 text-fuchsia-300" }), _jsx(CardTitle, { className: "text-lg font-medium normal-case tracking-normal text-white/90", children: "Developer Debug Panel" })] }), _jsxs("div", { className: "mt-3 space-y-3 text-xs text-white/75", children: [_jsxs("section", { className: "rounded-xl border border-white/10 bg-white/[0.03] p-3", children: [_jsxs("p", { className: "font-semibold text-fuchsia-200", children: ["Extracted Facts (", extractedFacts.length, ")"] }), _jsx("ul", { className: "mt-1 list-disc space-y-1 pl-5", children: extractedFacts.slice(0, 15).map((fact, idx) => (_jsxs("li", { children: ["[", fact.subject, "] ", fact.attribute, " = ", fact.value] }, `${fact.sentence}-${idx}`))) })] }), _jsxs("section", { className: "rounded-xl border border-white/10 bg-white/[0.03] p-3", children: [_jsxs("p", { className: "font-semibold text-fuchsia-200", children: ["Normalized Attributes (", normalized.length, ")"] }), _jsx("ul", { className: "mt-1 list-disc space-y-1 pl-5", children: normalized.slice(0, 15).map((item, idx) => (_jsxs("li", { children: ["[", item.subject, "] ", item.attribute, " ", "->", " ", item.normalized_value] }, `${item.sentence}-${idx}`))) })] }), _jsxs("section", { className: "rounded-xl border border-white/10 bg-white/[0.03] p-3", children: [_jsxs("p", { className: "font-semibold text-fuchsia-200", children: ["Detected Conflicts (", conflicts.length, ")"] }), _jsx("ul", { className: "mt-1 list-disc space-y-1 pl-5", children: conflicts.slice(0, 15).map((item, idx) => (_jsxs("li", { children: [item.conflict_types?.join(", ") || item.conflict_type, ": ", item.sentence_1, " ", "<->", " ", item.sentence_2] }, `${item.sentence_1}-${item.sentence_2}-${idx}`))) })] })] })] }));
}
