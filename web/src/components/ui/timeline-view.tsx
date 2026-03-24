import type { TimelineEvent } from "@/api";

type TimelineViewProps = {
  timeline: TimelineEvent[];
};

export default function TimelineView({ timeline }: TimelineViewProps) {
  const events = timeline.filter(
    (item) => !!item.subject && !!item.time && item.time.toLowerCase() !== "unspecified" && !!item.sentence,
  );

  return (
    <section className="rounded-2xl border border-white/10 bg-white/[0.04] p-4 backdrop-blur-xl">
      <h3 className="text-lg font-medium text-white/90">Timeline Visualization Panel</h3>
      {events.length === 0 ? (
        <p className="mt-3 text-sm text-white/70">No timeline events extracted.</p>
      ) : (
        <ul className="mt-3 space-y-2">
          {events.map((event, idx) => (
            <li key={`${event.sentence}-${idx}`} className="rounded-xl border border-white/10 bg-black/20 p-3 text-sm text-white/75">
              <p className="text-xs uppercase text-cyan-300">{event.time}</p>
              <p className="mt-1">{event.sentence}</p>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
