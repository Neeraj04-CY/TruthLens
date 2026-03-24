import { FileText } from "lucide-react";
import { DashboardCard, CardTitle, CardValue } from "./ui/cards";

type SummaryCardProps = {
  summary: string;
};

export default function SummaryCard({ summary }: SummaryCardProps) {
  return (
    <DashboardCard>
      <div className="flex items-center gap-2">
        <FileText className="h-4 w-4 text-cyan-300" />
        <CardTitle>System Insight</CardTitle>
      </div>
      <CardValue>{summary}</CardValue>
    </DashboardCard>
  );
}
