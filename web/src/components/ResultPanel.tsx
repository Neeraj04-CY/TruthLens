import { motion } from "framer-motion";
import type { AnalyzeResponse } from "../api";
import ConflictCard from "./ConflictCard";
import DecisionTraceCard from "./DecisionTraceCard";
import MetricsCard from "./MetricsCard";
import QuestionsCard from "./QuestionsCard";
import SummaryCard from "./SummaryCard";
import TruthCard from "./TruthCard";
import VerdictCard from "./VerdictCard";

type ResultPanelProps = {
  data: AnalyzeResponse | null;
};

export default function ResultPanel({ data }: ResultPanelProps) {
  if (!data) {
    return (
      <div className="rounded-2xl border border-dashed border-white/15 bg-black/20 p-6 text-sm text-slate-300">
        Run analysis to populate the TruthLens intelligence dashboard.
      </div>
    );
  }

  if (data.error) {
    return (
      <div className="rounded-2xl border border-rose-400/40 bg-rose-900/20 p-6 text-sm text-rose-200">
        {data.presentation_summary}
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35, ease: "easeOut" }}
      className="space-y-3"
    >
      <VerdictCard verdict={data.verdict} reliabilityScore={data.reliability_score} />
      <SummaryCard summary={data.presentation_summary} />
      <TruthCard topFact={data.top_fact} score={data.decision_trace.score} />
      <ConflictCard groupedConflicts={data.grouped_conflicts} summaryTable={data.conflict_summary_table} />
      <MetricsCard metrics={data.metrics} />
      <DecisionTraceCard decisionTrace={data.decision_trace} />
      <QuestionsCard questions={data.suggested_questions} />
    </motion.div>
  );
}
