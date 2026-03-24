import { BarChart3 } from "lucide-react";
import type { AnalyzeResponse } from "@/api";
import { DashboardCard, CardTitle } from "@/components/ui/cards";

type SignalMetricsCardProps = {
  metrics: AnalyzeResponse["metrics"];
};

export default function SignalMetricsCard({ metrics }: SignalMetricsCardProps) {
  const cards = [
    { label: "Extracted Facts Count", value: metrics.total_statements },
    { label: "Total Statements", value: metrics.total_statements },
    { label: "Attributes Detected", value: metrics.total_attributes_detected },
    { label: "Contradictions", value: metrics.contradictions },
    { label: "Average Confidence", value: metrics.avg_confidence.toFixed(2) },
    { label: "Most Conflicted Attribute", value: metrics.most_conflicted_attribute },
  ];

  return (
    <DashboardCard>
      <div className="flex items-center gap-2">
        <BarChart3 className="h-4 w-4 text-cyan-300" />
        <CardTitle className="text-lg font-medium normal-case tracking-normal text-white/90">Signal Metrics</CardTitle>
      </div>
      <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
        {cards.map((card) => (
          <div key={card.label} className="rounded-xl border border-white/10 bg-white/[0.03] p-3">
            <p className="text-[11px] uppercase tracking-[0.15em] text-white/50">{card.label}</p>
            <p className="mt-1 text-sm font-semibold text-white/90">{card.value}</p>
          </div>
        ))}
      </div>
    </DashboardCard>
  );
}
