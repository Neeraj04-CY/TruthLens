import { Footprints } from "lucide-react";
import type { AnalyzeResponse } from "../api";
import { DashboardCard, CardTitle } from "./ui/cards";

type DecisionTraceCardProps = {
  decisionTrace: AnalyzeResponse["decision_trace"];
};

export default function DecisionTraceCard({ decisionTrace }: DecisionTraceCardProps) {
  return (
    <DashboardCard>
      <div className="flex items-center gap-2">
        <Footprints className="h-4 w-4 text-cyan-300" />
        <CardTitle>Decision Trace</CardTitle>
      </div>
      <div className="mt-3 space-y-2 text-sm text-slate-200">
        <p>
          <span className="text-slate-400">Selected Statement: </span>
          {decisionTrace.selected_statement}
        </p>
        <p>
          <span className="text-slate-400">Score: </span>
          {decisionTrace.score.toFixed(2)}
        </p>
        <p>
          <span className="text-slate-400">Reason: </span>
          {decisionTrace.reason}
        </p>
        <div>
          <p className="text-slate-400">Penalties:</p>
          <ul className="mt-1 list-disc space-y-1 pl-5">
            {decisionTrace.penalty_summary.map((penalty) => (
              <li key={penalty}>{penalty}</li>
            ))}
          </ul>
        </div>
      </div>
    </DashboardCard>
  );
}
