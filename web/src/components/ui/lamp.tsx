import { motion } from "framer-motion";
import type { PropsWithChildren } from "react";

type LampHeaderProps = PropsWithChildren<{
  title: string;
  subtitle: string;
}>;

export function LampHeader({ title, subtitle, children }: LampHeaderProps) {
  return (
    <header className="relative overflow-hidden rounded-3xl border border-cyan-400/20 bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950 px-6 py-12 sm:px-10">
      <div className="pointer-events-none absolute inset-0">
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 0.5, scale: 1.15 }}
          transition={{ duration: 1.2, ease: "easeOut" }}
          className="absolute left-1/2 top-0 h-64 w-64 -translate-x-1/2 rounded-full bg-cyan-500/30 blur-3xl"
        />
        <motion.div
          initial={{ opacity: 0, y: -40 }}
          animate={{ opacity: 0.6, y: 0 }}
          transition={{ duration: 1.0, delay: 0.2, ease: "easeOut" }}
          className="absolute left-1/2 top-6 h-80 w-[36rem] -translate-x-1/2 rounded-full bg-indigo-500/20 blur-3xl"
        />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.65, ease: "easeOut" }}
        className="relative mx-auto max-w-4xl text-center"
      >
        <p className="mb-2 text-xs uppercase tracking-[0.28em] text-cyan-300">AI Intelligence Dashboard</p>
        <h1 className="bg-gradient-to-b from-cyan-200 to-slate-100 bg-clip-text text-4xl font-bold tracking-tight text-transparent sm:text-6xl">
          {title}
        </h1>
        <p className="mx-auto mt-3 max-w-2xl text-sm text-slate-300 sm:text-base">{subtitle}</p>
        {children}
      </motion.div>
    </header>
  );
}
