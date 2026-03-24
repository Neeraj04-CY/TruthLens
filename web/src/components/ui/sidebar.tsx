import type { PropsWithChildren } from "react";
import { cn } from "../../lib/utils";

type SidebarProps = PropsWithChildren<{
  className?: string;
}>;

export function SidebarPanel({ className, children }: SidebarProps) {
  return (
    <aside
      className={cn(
        "rounded-2xl border border-white/10 bg-slate-950/55 p-4 shadow-xl shadow-black/30 backdrop-blur-xl",
        className
      )}
    >
      {children}
    </aside>
  );
}
