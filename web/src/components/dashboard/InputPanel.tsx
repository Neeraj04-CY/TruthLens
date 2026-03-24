import { motion } from "framer-motion";
import { Bot, Eraser, FlaskConical, LocateFixed, Play, Sparkles } from "lucide-react";
import { DashboardCard, CardTitle } from "@/components/ui/cards";

type InputPanelProps = {
  text: string;
  loading: boolean;
  disabled: boolean;
  onTextChange: (value: string) => void;
  onAnalyze: () => void;
  onReset: () => void;
  onLoadDemo: (scenario: "clean" | "location" | "heavy_contradiction") => void;
};

const HOW_IT_WORKS =
  "TruthLens converts text into structured facts such as job, location, age, and diet. The system then compares these facts, detects contradictions, applies weighted penalties, and calculates a reliability score to determine which statement is most consistent.";

export default function InputPanel({ text, loading, disabled, onTextChange, onAnalyze, onReset, onLoadDemo }: InputPanelProps) {
  return (
    <DashboardCard className="h-full">
      <CardTitle className="text-xl font-semibold normal-case tracking-normal text-white">Controls + Input Panel</CardTitle>

      <div className="mt-4 grid grid-cols-1 gap-2">
        <button
          type="button"
          onClick={() => onLoadDemo("clean")}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-3 py-2 text-sm text-emerald-300 transition hover:bg-emerald-500/20 disabled:opacity-50"
        >
          <FlaskConical className="h-4 w-4" />
          Clean Demo
        </button>
        <button
          type="button"
          onClick={() => onLoadDemo("location")}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-xl border border-yellow-500/30 bg-yellow-500/10 px-3 py-2 text-sm text-yellow-300 transition hover:bg-yellow-500/20 disabled:opacity-50"
        >
          <LocateFixed className="h-4 w-4" />
          Location Conflict Demo
        </button>
        <button
          type="button"
          onClick={() => onLoadDemo("heavy_contradiction")}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-xl border border-red-500/30 bg-red-500/10 px-3 py-2 text-sm text-red-300 transition hover:bg-red-500/20 disabled:opacity-50"
        >
          <Sparkles className="h-4 w-4" />
          Heavy Contradiction Demo
        </button>
      </div>

      <textarea
        className="mt-4 h-64 w-full resize-none rounded-xl border border-white/10 bg-black/25 p-4 text-sm text-white/80 outline-none transition focus:border-cyan-400/60"
        placeholder="Paste multiple statements or a paragraph to analyze truth consistency and detect contradictions..."
        value={text}
        disabled={loading}
        onChange={(event) => onTextChange(event.target.value)}
      />

      <div className="mt-3 flex gap-2">
        <button
          type="button"
          onClick={onAnalyze}
          disabled={disabled || loading}
          className="inline-flex flex-1 items-center justify-center gap-2 rounded-xl bg-cyan-500 px-4 py-2 text-sm font-semibold text-slate-950 transition hover:bg-cyan-400 disabled:bg-slate-700 disabled:text-slate-400"
        >
          <Play className="h-4 w-4" />
          Analyze
        </button>
        <button
          type="button"
          onClick={onReset}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-white/15 bg-white/5 px-3 py-2 text-sm text-white/80 transition hover:bg-white/10 disabled:opacity-50"
        >
          <Eraser className="h-4 w-4" />
          Reset
        </button>
      </div>

      <details className="mt-4 rounded-xl border border-white/10 bg-white/[0.03] p-3">
        <summary className="cursor-pointer text-sm font-medium text-cyan-300">
          <span className="inline-flex items-center gap-2">
            <Bot className="h-4 w-4" />
            How TruthLens Works
          </span>
        </summary>
        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="mt-2 text-sm leading-relaxed text-white/70"
        >
          {HOW_IT_WORKS}
        </motion.p>
      </details>
    </DashboardCard>
  );
}
