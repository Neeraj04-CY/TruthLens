import { useMemo, useState } from "react";
import { motion } from "framer-motion";
import { Loader2 } from "lucide-react";
import { analyzeText, getDemoScenarios, type AnalyzeResponse } from "@/api";
import DecisionTraceCard from "@/components/dashboard/DecisionTraceCard";
import DetectedContradictionsCard from "@/components/dashboard/DetectedContradictionsCard";
import ContradictionSummaryCard from "@/components/dashboard/ContradictionSummaryCard";
import DebugPanelCard from "@/components/dashboard/DebugPanelCard";
import InputPanel from "@/components/dashboard/InputPanel";
import MostReliableStatementCard from "@/components/dashboard/MostReliableStatementCard";
import ReliabilityScoreCard from "@/components/dashboard/ReliabilityScoreCard";
import SignalMetricsCard from "@/components/dashboard/SignalMetricsCard";
import SuggestedQuestionsCard from "@/components/dashboard/SuggestedQuestionsCard";
import SystemInsightCard from "@/components/dashboard/SystemInsightCard";
import TrustVerdictCard from "@/components/dashboard/TrustVerdictCard";
import { DashboardCard } from "@/components/ui/cards";

export default function DashboardLayout() {
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [error, setError] = useState("");

  const disabled = useMemo(() => text.trim().length === 0, [text]);

  const handleAnalyze = async () => {
    if (disabled) {
      return;
    }

    setLoading(true);
    setError("");
    try {
      const response = await analyzeText(text);
      setResult(response);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unknown error";
      setError(`Analysis failed: ${message}`);
      setResult(null);
    } finally {
      setLoading(false);
    }
  };

  const handleLoadDemo = async (scenario: "clean" | "location" | "heavy_contradiction") => {
    setLoading(true);
    setError("");
    try {
      const demos = await getDemoScenarios();
      const keyMap = {
        clean: demos.clean_demo ?? demos.clean ?? "",
        location: demos.location_demo ?? demos.location ?? "",
        heavy_contradiction: demos.heavy_contradiction_demo ?? demos.heavy_contradiction ?? "",
      } as const;
      setText(keyMap[scenario]);
      setResult(null);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unknown error";
      setError(`Failed to load demo: ${message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setText("");
    setResult(null);
    setError("");
  };

  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 gap-4 xl:grid-cols-[360px_minmax(0,1fr)]">
        <InputPanel
          text={text}
          loading={loading}
          disabled={disabled}
          onTextChange={setText}
          onAnalyze={handleAnalyze}
          onReset={handleReset}
          onLoadDemo={handleLoadDemo}
        />

        <div className="space-y-4">
          {loading && (
            <motion.div
              initial={{ opacity: 0, y: -6 }}
              animate={{ opacity: 1, y: 0 }}
              className="inline-flex items-center gap-2 rounded-xl border border-cyan-400/30 bg-cyan-500/10 px-3 py-2 text-sm text-cyan-200"
            >
              <Loader2 className="h-4 w-4 animate-spin" />
              Running consistency analysis...
            </motion.div>
          )}

          {error && (
            <DashboardCard className="border-red-500/30 bg-red-500/10 text-red-200">
              {error}
            </DashboardCard>
          )}

          {!result && !loading && !error && (
            <DashboardCard className="text-sm text-white/70">
              Run a demo or paste statements to generate the TruthLens analysis dashboard.
            </DashboardCard>
          )}

          {result && !result.error && (
            <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
              <TrustVerdictCard verdict={result.verdict} />
              <ReliabilityScoreCard score={result.reliability_score} />
              <ContradictionSummaryCard metrics={result.metrics} conflictTypesSummary={result.conflict_types_summary} />
              <MostReliableStatementCard
                statement={result.top_fact}
                score={result.decision_trace.score}
              />
              <SystemInsightCard
                summary={
                  result.metrics.contradictions > 0 && result.presentation_summary.toLowerCase().includes("no contradictions detected")
                    ? "Contradictions were detected in the analyzed statements. Review conflict summary and debug panel for details."
                    : result.presentation_summary
                }
              />
              <SignalMetricsCard metrics={result.metrics} />
              <DecisionTraceCard trace={result.decision_trace} />
              <div className="md:col-span-2 xl:col-span-3">
                <DetectedContradictionsCard
                  groupedConflicts={result.grouped_conflicts}
                  summaryTable={result.conflict_summary_table}
                />
              </div>
              <div className="md:col-span-2 xl:col-span-3">
                <SuggestedQuestionsCard questions={result.suggested_questions} />
              </div>
              <div className="md:col-span-2 xl:col-span-3">
                <DebugPanelCard debugData={result.debug_data} />
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
