import { ShieldAlert, ShieldCheck, ShieldQuestion } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";

type TrustVerdictCardProps = {
  verdict: string;
};

function verdictStyles(verdict: string): string {
  const level = verdict.toLowerCase();
  if (level.includes("high")) {
    return "bg-emerald-500/10 text-emerald-400 border-emerald-500/30";
  }
  if (level.includes("moderate")) {
    return "bg-yellow-500/10 text-yellow-400 border-yellow-500/30";
  }
  return "bg-red-500/10 text-red-400 border-red-500/30";
}

function verdictIcon(verdict: string) {
  const level = verdict.toLowerCase();
  if (level.includes("high")) {
    return <ShieldCheck className="h-4 w-4 text-emerald-400" />;
  }
  if (level.includes("moderate")) {
    return <ShieldQuestion className="h-4 w-4 text-yellow-400" />;
  }
  return <ShieldAlert className="h-4 w-4 text-red-400" />;
}

export default function TrustVerdictCard({ verdict }: TrustVerdictCardProps) {
  return (
    <DashboardCard className="shadow-cyan-900/20">
      <CardTitle className="text-lg font-medium normal-case tracking-normal text-white/90">Trust Verdict</CardTitle>
      <div className="mt-4 flex items-center justify-between">
        <span className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-sm font-semibold ${verdictStyles(verdict)}`}>
          {verdictIcon(verdict)}
          {verdict}
        </span>
      </div>
    </DashboardCard>
  );
}
