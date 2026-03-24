import type { AnalyzeResponse } from "@/api";
import { Bug } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";

type DebugPanelCardProps = {
  debugData?: AnalyzeResponse["debug_data"];
};

export default function DebugPanelCard({ debugData }: DebugPanelCardProps) {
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

  return (
    <DashboardCard>
      <div className="flex items-center gap-2">
        <Bug className="h-4 w-4 text-fuchsia-300" />
        <CardTitle className="text-lg font-medium normal-case tracking-normal text-white/90">Developer Debug Panel</CardTitle>
      </div>

      <div className="mt-3 space-y-3 text-xs text-white/75">
        <section className="rounded-xl border border-white/10 bg-white/[0.03] p-3">
          <p className="font-semibold text-fuchsia-200">Extracted Facts ({extractedFacts.length})</p>
          <ul className="mt-1 list-disc space-y-1 pl-5">
            {extractedFacts.slice(0, 15).map((fact, idx) => (
              <li key={`${fact.sentence}-${idx}`}>
                [{fact.subject}] {fact.attribute} = {fact.value}
              </li>
            ))}
          </ul>
        </section>

        <section className="rounded-xl border border-white/10 bg-white/[0.03] p-3">
          <p className="font-semibold text-fuchsia-200">Normalized Attributes ({normalized.length})</p>
          <ul className="mt-1 list-disc space-y-1 pl-5">
            {normalized.slice(0, 15).map((item, idx) => (
              <li key={`${item.sentence}-${idx}`}>
                [{item.subject}] {item.attribute} {"->"} {item.normalized_value}
              </li>
            ))}
          </ul>
        </section>

        <section className="rounded-xl border border-white/10 bg-white/[0.03] p-3">
          <p className="font-semibold text-fuchsia-200">Detected Conflicts ({conflicts.length})</p>
          <ul className="mt-1 list-disc space-y-1 pl-5">
            {conflicts.slice(0, 15).map((item, idx) => (
              <li key={`${item.sentence_1}-${item.sentence_2}-${idx}`}>
                {item.conflict_types?.join(", ") || item.conflict_type}: {item.sentence_1} {"<->"} {item.sentence_2}
              </li>
            ))}
          </ul>
        </section>
      </div>
    </DashboardCard>
  );
}
