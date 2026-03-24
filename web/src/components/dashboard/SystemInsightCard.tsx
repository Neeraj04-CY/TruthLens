import { FileText } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";

type SystemInsightCardProps = {
  summary: string;
};

export default function SystemInsightCard({ summary }: SystemInsightCardProps) {
  return (
    <DashboardCard>
      <div className="flex items-center gap-2">
        <FileText className="h-4 w-4 text-cyan-300" />
        <CardTitle className="text-lg font-medium normal-case tracking-normal text-white/90">System Insight</CardTitle>
      </div>
      <p className="mt-3 text-sm leading-relaxed text-white/70">{summary}</p>
    </DashboardCard>
  );
}
