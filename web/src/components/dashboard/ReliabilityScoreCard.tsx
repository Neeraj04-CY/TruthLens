import { motion } from "framer-motion";
import { Gauge } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";

type ReliabilityScoreCardProps = {
  score: number;
};

function barColor(score: number): string {
  if (score >= 0.75) {
    return "bg-emerald-400";
  }
  if (score >= 0.4) {
    return "bg-yellow-400";
  }
  return "bg-red-400";
}

export default function ReliabilityScoreCard({ score }: ReliabilityScoreCardProps) {
  const normalized = Math.max(0, Math.min(1, score));

  return (
    <DashboardCard>
      <CardTitle className="text-lg font-medium normal-case tracking-normal text-white/90">Reliability Score</CardTitle>
      <div className="mt-4 flex items-center justify-between text-sm text-white/70">
        <span className="inline-flex items-center gap-2">
          <Gauge className="h-4 w-4 text-cyan-300" />
          Score
        </span>
        <span className="font-semibold text-white">{normalized.toFixed(2)}</span>
      </div>
      <div className="mt-3 h-3 w-full overflow-hidden rounded-full bg-slate-800">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${Math.round(normalized * 100)}%` }}
          transition={{ duration: 0.6, ease: "easeOut" }}
          className={`h-full ${barColor(normalized)}`}
        />
      </div>
    </DashboardCard>
  );
}
