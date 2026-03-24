import type { AnalyzeFilesResponse } from "@/api";

type ConflictCardsProps = {
  groupedConflicts: AnalyzeFilesResponse["grouped_conflicts"];
  summaryTable: AnalyzeFilesResponse["conflict_summary_table"];
};

export default function ConflictCards({ groupedConflicts, summaryTable }: ConflictCardsProps) {
  const filteredSummary = summaryTable.filter((row) => {
    const attr = row.attribute.toLowerCase();
    return attr !== "unspecified" && attr !== "unknown";
  });

  const filteredGroups = groupedConflicts.filter((group) => {
    const attr = group.attribute.toLowerCase();
    return attr !== "unspecified" && attr !== "unknown";
  });

  return (
    <section className="space-y-3 rounded-2xl border border-white/10 bg-white/[0.04] p-4 backdrop-blur-xl">
      <h3 className="text-lg font-medium text-white/90">Conflict Visualization Panel</h3>

      <div className="flex flex-wrap gap-2">
        {filteredSummary.map((row) => (
          <span key={row.attribute} className="rounded-full border border-cyan-400/30 bg-cyan-500/10 px-2 py-0.5 text-xs text-cyan-200">
            {row.attribute}:{row.conflicts}
          </span>
        ))}
      </div>

      <div className="space-y-2">
        {filteredGroups.map((group, index) => (
          <div key={`${group.group}-${index}`} className="rounded-xl border border-white/10 bg-black/20 p-3">
            <p className="text-sm font-semibold uppercase text-cyan-300">{group.group}</p>
            <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-white/75">
              {group.statements.map((statement) => (
                <li key={statement}>{statement}</li>
              ))}
            </ul>
          </div>
        ))}
      </div>
    </section>
  );
}
