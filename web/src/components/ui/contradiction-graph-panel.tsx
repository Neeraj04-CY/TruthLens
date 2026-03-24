import type { AnalyzeFilesResponse } from "@/api";

type ContradictionGraphPanelProps = {
  graph: AnalyzeFilesResponse["contradiction_graph"];
};

export default function ContradictionGraphPanel({ graph }: ContradictionGraphPanelProps) {
  const nodes = graph ?? [];

  return (
    <section className="rounded-2xl border border-white/10 bg-white/[0.04] p-4 backdrop-blur-xl">
      <h3 className="text-lg font-medium text-white/90">Contradiction Graph</h3>
      {nodes.length === 0 ? (
        <p className="mt-3 text-sm text-white/70">No contradiction graph entries available.</p>
      ) : (
        <div className="mt-3 space-y-2">
          {nodes.map((node, idx) => {
            const values = node.statements.map((item) => item.value).filter(Boolean);
            return (
              <div key={`${node.subject}-${node.attribute}-${idx}`} className="rounded-xl border border-white/10 bg-black/20 p-3">
                <p className="text-xs uppercase tracking-[0.12em] text-cyan-300">
                  {node.subject} - {node.attribute}
                </p>
                <p className="mt-1 text-sm text-white/85">{values.join(" X ") || "No values"}</p>
                <p className="mt-1 text-xs text-white/60">{node.conflicts ? "Conflict detected" : "No conflict detected"}</p>
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}
