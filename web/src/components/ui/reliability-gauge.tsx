import { motion } from "framer-motion";

type ReliabilityGaugeProps = {
  score: number;
};

export default function ReliabilityGauge({ score }: ReliabilityGaugeProps) {
  const normalized = Math.max(0, Math.min(1, score));
  const color = normalized >= 0.75 ? "bg-emerald-400" : normalized >= 0.4 ? "bg-yellow-400" : "bg-red-400";

  return (
    <div>
      <div className="mb-1 flex items-center justify-between text-sm text-white/70">
        <span>Reliability Score</span>
        <span className="font-semibold text-white">{normalized.toFixed(2)}</span>
      </div>
      <div className="h-3 w-full overflow-hidden rounded-full bg-slate-800">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${Math.round(normalized * 100)}%` }}
          transition={{ duration: 0.5, ease: "easeOut" }}
          className={`h-full ${color}`}
        />
      </div>
    </div>
  );
}
