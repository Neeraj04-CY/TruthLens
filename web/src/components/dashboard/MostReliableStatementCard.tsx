import { Sparkles } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";

type MostReliableStatementCardProps = {
  statement: string;
  score: number;
};

export default function MostReliableStatementCard({ statement, score }: MostReliableStatementCardProps) {
  return (
    <DashboardCard className="shadow-cyan-900/20">
      <div className="flex items-center gap-2">
        <Sparkles className="h-4 w-4 text-cyan-300" />
        <CardTitle className="text-lg font-medium normal-case tracking-normal text-white/90">Most Reliable Statement</CardTitle>
      </div>
      <p className="mt-3 text-sm text-white/85">{statement || "Uncertain"}</p>
      <p className="mt-2 text-xs text-cyan-300">Confidence: {score.toFixed(2)}</p>
    </DashboardCard>
  );
}
