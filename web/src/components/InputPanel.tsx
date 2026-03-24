import { motion } from "framer-motion";
import { Bot, Eraser, FlaskConical, LocateFixed, Play, Sparkles } from "lucide-react";
import { SidebarPanel } from "./ui/sidebar";

type InputPanelProps = {
  onLoadDemo: (scenario: "clean" | "location" | "heavy_contradiction") => void;
  onAnalyze: () => void;
  onReset: () => void;
  disabled: boolean;
  loading: boolean;
};

const PANEL_TEXT =
  "TruthLens converts text into structured facts such as job, location, age, and diet. The system then compares these facts, detects contradictions, applies weighted penalties, and calculates a reliability score to determine which statement is most consistent.";

export default function InputPanel({ onLoadDemo, onAnalyze, onReset, disabled, loading }: InputPanelProps) {
  return (
    <SidebarPanel>
      <p className="mb-3 text-xs uppercase tracking-[0.2em] text-cyan-300">Controls</p>

      <div className="space-y-2">
        <button
          type="button"
          onClick={() => onLoadDemo("clean")}
          disabled={loading}
          className="flex w-full items-center gap-2 rounded-xl border border-white/15 bg-black/20 px-3 py-2 text-sm text-slate-100 transition hover:border-emerald-300/60 hover:bg-emerald-500/10 disabled:opacity-50"
        >
          <FlaskConical className="h-4 w-4 text-emerald-300" />
          Clean Demo
        </button>
        <button
          type="button"
          onClick={() => onLoadDemo("location")}
          disabled={loading}
          className="flex w-full items-center gap-2 rounded-xl border border-white/15 bg-black/20 px-3 py-2 text-sm text-slate-100 transition hover:border-amber-300/60 hover:bg-amber-500/10 disabled:opacity-50"
        >
          <LocateFixed className="h-4 w-4 text-amber-300" />
          Location Conflict Demo
        </button>
        <button
          type="button"
          onClick={() => onLoadDemo("heavy_contradiction")}
          disabled={loading}
          className="flex w-full items-center gap-2 rounded-xl border border-white/15 bg-black/20 px-3 py-2 text-sm text-slate-100 transition hover:border-rose-300/60 hover:bg-rose-500/10 disabled:opacity-50"
        >
          <Sparkles className="h-4 w-4 text-rose-300" />
          Heavy Contradiction Demo
        </button>
      </div>

      <div className="mt-4 flex gap-2">
        <button
          type="button"
          onClick={onAnalyze}
          disabled={disabled || loading}
          className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-cyan-500 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-cyan-400 disabled:bg-slate-700 disabled:text-slate-400"
        >
          <Play className="h-4 w-4" />
          Analyze
        </button>
        <button
          type="button"
          onClick={onReset}
          disabled={loading}
          className="flex items-center justify-center gap-2 rounded-xl border border-white/15 bg-black/20 px-3 py-2.5 text-sm text-slate-100 transition hover:border-white/30 disabled:opacity-50"
        >
          <Eraser className="h-4 w-4" />
          Reset
        </button>
      </div>

      <details className="mt-4 rounded-xl border border-white/10 bg-black/20 p-3">
        <summary className="cursor-pointer text-sm font-semibold text-cyan-300">
          <span className="inline-flex items-center gap-2">
            <Bot className="h-4 w-4" />
            How TruthLens Works
          </span>
        </summary>
        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.3 }}
          className="mt-2 text-sm leading-relaxed text-slate-300"
        >
          {PANEL_TEXT}
        </motion.p>
      </details>
    </SidebarPanel>
  );
}
