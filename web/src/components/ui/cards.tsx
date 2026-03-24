import type { PropsWithChildren } from "react";
import { cn } from "../../lib/utils";

type CardProps = PropsWithChildren<{
  className?: string;
}>;

export function DashboardCard({ className, children }: CardProps) {
  return (
    <article
      className={cn(
        "rounded-2xl border border-white/10 bg-white/5 p-4 shadow-lg shadow-black/20 backdrop-blur-xl transition-all duration-300 hover:border-cyan-300/40 hover:shadow-cyan-900/20",
        className
      )}
    >
      {children}
    </article>
  );
}

export function CardTitle({ className, children }: CardProps) {
  return (
    <h3 className={cn("text-xs font-semibold uppercase tracking-[0.2em] text-slate-300", className)}>
      {children}
    </h3>
  );
}

export function CardValue({ className, children }: CardProps) {
  return <p className={cn("mt-2 text-sm text-slate-100", className)}>{children}</p>;
}
