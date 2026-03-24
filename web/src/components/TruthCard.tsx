import { Sparkles } from "lucide-react";
import { DashboardCard, CardTitle, CardValue } from "./ui/cards";

type TruthCardProps = {
  topFact: string;
  score: number;
};

export default function TruthCard({ topFact, score }: TruthCardProps) {
  return (
    <DashboardCard>
      <div className="flex items-center gap-2">
        <Sparkles className="h-4 w-4 text-cyan-300" />
        <CardTitle>Most Likely Truth</CardTitle>
      </div>
      <CardValue className="font-medium">{topFact || "Uncertain"}</CardValue>
      <p className="mt-2 text-xs text-cyan-300">Confidence Score: {score.toFixed(2)}</p>
    </DashboardCard>
  );
}
