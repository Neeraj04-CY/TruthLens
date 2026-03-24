import type { AnalyzeResponse } from "@/api";
import { AlertTriangle } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";

type ContradictionSummaryCardProps = {
  metrics: AnalyzeResponse["metrics"];
  conflictTypesSummary?: AnalyzeResponse["conflict_types_summary"];
};

export default function ContradictionSummaryCard({ metrics, conflictTypesSummary }: ContradictionSummaryCardProps) {
  const types = conflictTypesSummary ?? [];

  return (
    <DashboardCard>
      <div className="flex items-center gap-2">
        <AlertTriangle className="h-4 w-4 text-orange-300" />
        <CardTitle className="text-lg font-medium normal-case tracking-normal text-white/90">Contradiction Summary</CardTitle>
      </div>

      <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
        <div className="rounded-xl border border-white/10 bg-white/[0.03] p-3">
          <p className="text-[11px] uppercase tracking-[0.15em] text-white/50">Total Contradictions</p>
          <p className="mt-1 text-sm font-semibold text-white/90">{metrics.contradictions}</p>
        </div>
        <div className="rounded-xl border border-white/10 bg-white/[0.03] p-3">
          <p className="text-[11px] uppercase tracking-[0.15em] text-white/50">Most Conflicted Attribute</p>
          <p className="mt-1 text-sm font-semibold text-white/90">{metrics.most_conflicted_attribute}</p>
        </div>
      </div>

      <div className="mt-3 flex flex-wrap gap-2">
        {types.length === 0 ? (
          <span className="text-xs text-white/60">No conflict types recorded.</span>
        ) : (
          types.map((item) => (
            <span key={item.type} className="rounded-full border border-orange-400/30 bg-orange-500/10 px-2 py-0.5 text-xs text-orange-200">
              {item.type}:{item.count}
            </span>
          ))
        )}
      </div>
    </DashboardCard>
  );
}
