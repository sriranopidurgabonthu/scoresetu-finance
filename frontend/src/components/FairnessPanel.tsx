"use client";

import { Scale } from "lucide-react";
import type { FairnessReport } from "@/lib/api";
import { ExplainTooltip } from "./ExplainTooltip";

interface FairnessPanelProps {
  report: FairnessReport | null;
  title: string;
}

export function FairnessPanel({ report, title }: FairnessPanelProps) {
  if (!report) {
    return (
      <div className="rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-8 text-center text-sm text-slate-500">
        Loading fairness & bias audit report...
      </div>
    );
  }

  const sections = [
    { key: "gender" as const, label: "By Gender (Synthetic)" },
    { key: "region" as const, label: "By Region (Synthetic)" },
    { key: "occupation" as const, label: "By Occupation (Synthetic)" },
  ];

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <h3 className="font-semibold text-slate-900 dark:text-white flex items-center gap-2">
            <Scale className="w-5 h-5 text-teal-600" />
            {title}
          </h3>
          <span
            className={`px-3 py-1 rounded-full text-xs font-semibold ${
              report.status === "PASS"
                ? "bg-emerald-100 text-emerald-800"
                : "bg-amber-100 text-amber-800"
            }`}
          >
            Parity Status: {report.status}
          </span>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-6">
          <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-3.5">
            <div className="text-xs text-slate-500 flex items-center">
              Population Mean
              <ExplainTooltip text="Average score across all 5,000 synthetic users." />
            </div>
            <div className="text-xl font-bold text-slate-900 dark:text-white mt-1">
              {report.overall_mean}
            </div>
          </div>
          <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-3.5">
            <div className="text-xs text-slate-500 flex items-center">
              Gender Gap
              <ExplainTooltip text="Max mean score difference across gender groups. Target < 25 pts." />
            </div>
            <div className="text-xl font-bold text-slate-900 dark:text-white mt-1">
              {report.gender_gap_pts} pts
            </div>
          </div>
          <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-3.5">
            <div className="text-xs text-slate-500 flex items-center">
              Region Gap
              <ExplainTooltip text="Max mean score difference across geographic regions. Target < 25 pts." />
            </div>
            <div className="text-xl font-bold text-slate-900 dark:text-white mt-1">
              {report.region_gap_pts} pts
            </div>
          </div>
          <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-3.5">
            <div className="text-xs text-slate-500 flex items-center">
              Validation ROC-AUC
              <ExplainTooltip text="Model discrimination ability on 20% holdout synthetic split." />
            </div>
            <div className="text-xl font-bold text-slate-900 dark:text-white mt-1">
              {report.roc_auc}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {sections.map((sec) => (
            <div
              key={sec.key}
              className="rounded-xl border border-slate-200 dark:border-slate-700 p-4"
            >
              <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-3">
                {sec.label}
              </h4>
              <div className="space-y-2.5">
                {report.groups[sec.key].map((g) => (
                  <div key={g.group} className="flex items-center justify-between text-xs sm:text-sm">
                    <span className="capitalize font-medium text-slate-700 dark:text-slate-200">
                      {g.group.replace("_", " ")} ({g.count})
                    </span>
                    <span className="font-mono font-semibold text-slate-900 dark:text-white">
                      {g.mean_score} <span className="text-xs text-slate-400">({g.low_risk_pct}% Low)</span>
                    </span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
