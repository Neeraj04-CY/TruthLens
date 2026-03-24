import { motion } from "framer-motion";
import { Gauge, ShieldAlert, ShieldCheck, ShieldQuestion } from "lucide-react";
import { DashboardCard, CardTitle, CardValue } from "./ui/cards";

type VerdictCardProps = {
  verdict: string;
  reliabilityScore: number;
};

function reliabilityColor(score: number): string {
  if (score >= 0.75) {
    return "bg-emerald-400";
  }
  if (score >= 0.4) {
    return "bg-amber-400";
  }
  return "bg-rose-400";
}

function verdictIcon(verdict: string) {
  const lowered = verdict.toLowerCase();
  if (lowered.includes("high")) {
    return <ShieldCheck className="h-4 w-4 text-emerald-300" />;
  }
  if (lowered.includes("moderate")) {
    return <ShieldQuestion className="h-4 w-4 text-amber-300" />;
  }
  return <ShieldAlert className="h-4 w-4 text-rose-300" />;
}

export default function VerdictCard({ verdict, reliabilityScore }: VerdictCardProps) {
  const score = Math.max(0, Math.min(1, reliabilityScore || 0));
  const blocks = `${"█".repeat(Math.round(score * 10))}${"░".repeat(10 - Math.round(score * 10))}`;

  return (
    <DashboardCard>
      <div className="flex items-center justify-between">
        <CardTitle>Trust Verdict</CardTitle>
        {verdictIcon(verdict)}
      </div>
      <CardValue className="text-lg font-semibold text-slate-100">{verdict}</CardValue>

      <div className="mt-4">
        <div className="mb-1 flex items-center justify-between text-xs text-slate-400">
          <span className="inline-flex items-center gap-1">
            <Gauge className="h-3.5 w-3.5" />
            Reliability Score
          </span>
          <span>{score.toFixed(2)}</span>
        </div>
        <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-700">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${Math.round(score * 100)}%` }}
            transition={{ duration: 0.6, ease: "easeOut" }}
            className={`h-full ${reliabilityColor(score)}`}
          />
        </div>
        <p className="mt-2 text-xs text-slate-300">[{blocks}]</p>
      </div>
    </DashboardCard>
  );
}
