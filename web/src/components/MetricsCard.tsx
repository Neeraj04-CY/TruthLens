import { Activity } from "lucide-react";
import type { AnalyzeResponse } from "../api";
import { DashboardCard, CardTitle } from "./ui/cards";

type MetricsCardProps = {
  metrics: AnalyzeResponse["metrics"];
};

export default function MetricsCard({ metrics }: MetricsCardProps) {
  const items = [
    { label: "Total Statements", value: metrics.total_statements },
    { label: "Attributes Detected", value: metrics.total_attributes_detected },
    { label: "Contradictions", value: metrics.contradictions },
    { label: "Average Confidence", value: metrics.avg_confidence.toFixed(2) },
    { label: "Most Conflicted Attribute", value: metrics.most_conflicted_attribute },
  ];

  return (
    <DashboardCard>
      <div className="flex items-center gap-2">
        <Activity className="h-4 w-4 text-cyan-300" />
        <CardTitle>Signal Metrics</CardTitle>
      </div>
      <div className="mt-3 grid gap-2 sm:grid-cols-2">
        {items.map((item) => (
          <div key={item.label} className="rounded-xl border border-white/10 bg-black/20 p-2.5">
            <p className="text-[11px] uppercase tracking-[0.14em] text-slate-400">{item.label}</p>
            <p className="mt-1 text-sm font-semibold text-slate-100">{item.value}</p>
          </div>
        ))}
      </div>
    </DashboardCard>
  );
}
