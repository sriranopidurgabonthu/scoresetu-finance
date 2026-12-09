"use client";

import { useState } from "react";
import { HelpCircle } from "lucide-react";

interface ExplainTooltipProps {
  text: string;
  label?: string;
}

export function ExplainTooltip({ text, label = "Explain this" }: ExplainTooltipProps) {
  const [open, setOpen] = useState(false);

  return (
    <span className="relative inline-flex items-center ml-1.5 align-middle">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        onMouseEnter={() => setOpen(true)}
        onMouseLeave={() => setOpen(false)}
        aria-label={label}
        className="inline-flex items-center gap-0.5 text-xs text-teal-700 dark:text-teal-300 hover:text-teal-900 focus:outline-none"
      >
        <HelpCircle className="w-3.5 h-3.5" />
      </button>
      {open && (
        <span
          role="tooltip"
          className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 z-50 w-60 rounded-lg bg-slate-900 text-white text-xs leading-relaxed px-3 py-2 shadow-lg pointer-events-none"
        >
          {text}
        </span>
      )}
    </span>
  );
}
