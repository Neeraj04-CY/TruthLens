import { motion } from "framer-motion";

type HeroGeometricProps = {
  badge: string;
  title1: string;
  title2: string;
};

export default function HeroGeometric({ badge, title1, title2 }: HeroGeometricProps) {
  return (
    <section className="relative flex min-h-[88vh] items-center justify-center overflow-hidden border-b border-white/10 bg-slate-950">
      <div className="pointer-events-none absolute inset-0">
        <div className="absolute -left-24 top-16 h-72 w-72 rounded-full bg-cyan-500/20 blur-3xl" />
        <div className="absolute -right-20 top-1/4 h-80 w-80 rounded-full bg-indigo-500/20 blur-3xl" />
        <div className="absolute bottom-0 left-1/2 h-60 w-[44rem] -translate-x-1/2 rounded-full bg-fuchsia-500/10 blur-3xl" />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.7, ease: "easeOut" }}
        className="relative z-10 mx-auto max-w-5xl px-6 text-center"
      >
        <span className="inline-flex rounded-full border border-cyan-400/35 bg-cyan-500/10 px-4 py-1 text-xs font-semibold uppercase tracking-[0.24em] text-cyan-200">
          {badge}
        </span>
        <h1 className="mt-6 text-5xl font-bold tracking-tight text-white sm:text-6xl lg:text-7xl">{title1}</h1>
        <h2 className="mt-3 bg-gradient-to-r from-cyan-300 via-indigo-200 to-slate-100 bg-clip-text text-3xl font-semibold tracking-tight text-transparent sm:text-4xl lg:text-5xl">
          {title2}
        </h2>
        <p className="mx-auto mt-6 max-w-3xl text-sm leading-relaxed text-white/70 sm:text-base">
          Analyze conflicting narratives, detect attribute-level inconsistencies, and surface the most reliable statement with transparent decision traces.
        </p>
      </motion.div>
    </section>
  );
}
