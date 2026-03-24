import { AlertTriangle } from "lucide-react";
import type { AnalyzeResponse } from "../api";
import { DashboardCard, CardTitle } from "./ui/cards";

type ConflictCardProps = {
  groupedConflicts: AnalyzeResponse["grouped_conflicts"];
  summaryTable: AnalyzeResponse["conflict_summary_table"];
};

export default function ConflictCard({ groupedConflicts, summaryTable }: ConflictCardProps) {
  return (
    <DashboardCard>
      <div className="flex items-center gap-2">
        <AlertTriangle className="h-4 w-4 text-rose-300" />
        <CardTitle>Detected Contradictions</CardTitle>
      </div>

      {groupedConflicts.length === 0 ? (
        <p className="mt-3 text-sm text-slate-300">No contradictions detected.</p>
      ) : (
        <div className="mt-3 space-y-3">
          <div className="flex flex-wrap gap-2">
            {summaryTable.map((row) => (
              <span
                key={row.attribute}
                className="rounded-full border border-cyan-300/30 bg-cyan-500/10 px-2 py-0.5 text-[11px] text-cyan-200"
              >
                {row.attribute}: {row.conflicts}
              </span>
            ))}
          </div>
          {groupedConflicts.map((group, index) => (
            <section key={`${group.group}-${index}`} className="rounded-xl border border-white/10 bg-black/20 p-3">
              <p className="text-xs font-semibold uppercase tracking-[0.15em] text-cyan-300">{group.group}</p>
              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-200">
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
