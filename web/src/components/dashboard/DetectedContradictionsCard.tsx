import type { AnalyzeResponse } from "@/api";
import { DashboardCard, CardTitle } from "@/components/ui/cards";

type DetectedContradictionsCardProps = {
  groupedConflicts: AnalyzeResponse["grouped_conflicts"];
  summaryTable: AnalyzeResponse["conflict_summary_table"];
};

export default function DetectedContradictionsCard({ groupedConflicts, summaryTable }: DetectedContradictionsCardProps) {
  const filteredSummary = summaryTable.filter((row) => {
    const attr = row.attribute.toLowerCase();
    return attr !== "unspecified" && attr !== "unknown";
  });

  const filteredGroups = groupedConflicts.filter((group) => {
    const attr = group.attribute.toLowerCase();
    return attr !== "unspecified" && attr !== "unknown";
  });

  return (
    <DashboardCard>
      <CardTitle className="text-lg font-medium normal-case tracking-normal text-white/90">Detected Contradictions</CardTitle>

      {filteredSummary.length > 0 && (
        <div className="mt-3 flex flex-wrap gap-2">
          {filteredSummary.map((row) => (
            <span
              key={row.attribute}
              className="rounded-full border border-cyan-400/30 bg-cyan-500/10 px-2 py-0.5 text-xs text-cyan-200"
            >
              {row.attribute}:{row.conflicts}
            </span>
          ))}
        </div>
      )}

      {filteredGroups.length === 0 ? (
        <p className="mt-3 text-sm text-white/70">No conflicts detected.</p>
      ) : (
        <div className="mt-3 space-y-3">
          {filteredGroups.map((group, index) => (
            <section key={`${group.group}-${index}`} className="rounded-xl border border-white/10 bg-white/[0.03] p-3">
              <p className="text-sm font-semibold uppercase text-cyan-300">{group.group}</p>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-white/75">
                {group.statements.map((statement) => (
                  <li key={statement}>{statement}</li>
                ))}
              </ul>
            </section>
          ))}
        </div>
      )}
    </DashboardCard>
  );
}
