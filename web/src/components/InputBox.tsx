type InputBoxProps = {
  value: string;
  onChange: (value: string) => void;
  onSubmit: () => void;
  onLoadDemo: (scenario: "clean" | "location" | "heavy_contradiction") => void;
  onReset: () => void;
  disabled: boolean;
  loading: boolean;
};

export default function InputBox({ value, onChange, onSubmit, onLoadDemo, onReset, disabled, loading }: InputBoxProps) {
  return (
    <section className="rounded-2xl border border-slate-700/70 bg-slate-900/70 p-5 shadow-xl shadow-blue-950/40">
      <div className="mb-3 flex flex-wrap gap-2">
        <button
          type="button"
          onClick={() => onLoadDemo("clean")}
          disabled={loading}
          className="rounded-lg border border-slate-600 px-3 py-1.5 text-xs text-slate-200 transition hover:border-cyan-400 disabled:cursor-not-allowed disabled:opacity-50"
        >
          Load Clean Demo
        </button>
        <button
          type="button"
          onClick={() => onLoadDemo("location")}
          disabled={loading}
          className="rounded-lg border border-slate-600 px-3 py-1.5 text-xs text-slate-200 transition hover:border-cyan-400 disabled:cursor-not-allowed disabled:opacity-50"
        >
          Load Location Demo
        </button>
        <button
          type="button"
          onClick={() => onLoadDemo("heavy_contradiction")}
          disabled={loading}
          className="rounded-lg border border-slate-600 px-3 py-1.5 text-xs text-slate-200 transition hover:border-cyan-400 disabled:cursor-not-allowed disabled:opacity-50"
        >
          Load Heavy Demo
        </button>
      </div>

      <textarea
        className="h-48 w-full resize-none rounded-xl border border-slate-700 bg-slate-950/70 p-4 text-sm text-slate-100 outline-none transition focus:border-cyan-400"
        placeholder="Paste statements, conversations, or news..."
        value={value}
        disabled={loading}
        onChange={(event) => onChange(event.target.value)}
      />

      <div className="mt-4 flex justify-end gap-2">
        <button
          type="button"
          onClick={onReset}
          disabled={loading}
          className="inline-flex min-w-28 items-center justify-center rounded-xl border border-slate-600 px-4 py-3 text-sm font-semibold text-slate-200 transition hover:border-slate-400 disabled:cursor-not-allowed disabled:opacity-50"
        >
          Reset
        </button>
        <button
          type="button"
          onClick={onSubmit}
          disabled={disabled || loading}
          className="inline-flex min-w-40 items-center justify-center rounded-xl bg-cyan-500 px-5 py-3 text-sm font-semibold text-slate-950 transition hover:bg-cyan-400 disabled:cursor-not-allowed disabled:bg-slate-700 disabled:text-slate-400"
        >
          {loading ? "Analyzing..." : "Analyze Truth"}
        </button>
      </div>
    </section>
  );
}
