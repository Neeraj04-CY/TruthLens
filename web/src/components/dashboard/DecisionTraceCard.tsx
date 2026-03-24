import { Workflow } from "lucide-react";
import type { AnalyzeResponse } from "@/api";
import { DashboardCard, CardTitle } from "@/components/ui/cards";

type DecisionTraceCardProps = {
  trace: AnalyzeResponse["decision_trace"];
};

export default function DecisionTraceCard({ trace }: DecisionTraceCardProps) {
  return (
    <DashboardCard>
      <div className="flex items-center gap-2">
        <Workflow className="h-4 w-4 text-cyan-300" />
        <CardTitle className="text-lg font-medium normal-case tracking-normal text-white/90">Decision Trace</CardTitle>
      </div>

      <div className="mt-3 space-y-2 text-sm text-white/75">
        <p>
          <span className="text-white/50">Selected Statement: </span>
          {trace.selected_statement}
        </p>
        <p>
          <span className="text-white/50">Score: </span>
          {trace.score.toFixed(2)}
        </p>
        <p>
          <span className="text-white/50">Reason: </span>
          {trace.reason}
        </p>
        <div>
          <p className="text-white/50">Penalty Summary:</p>
          <ul className="mt-1 list-disc space-y-1 pl-5">
            {trace.penalty_summary.map((penalty) => (
              <li key={penalty}>{penalty}</li>
            ))}
          </ul>
        </div>
      </div>
    </DashboardCard>
  );
}
