"use client";

import { Building2, AlertCircle, CheckCircle, FileWarning } from "lucide-react";
import type { ScoreResponse } from "@/lib/api";
import { ExplainTooltip } from "./ExplainTooltip";

interface LenderViewProps {
  data: ScoreResponse;
  title: string;
}

export function LenderView({ data, title }: LenderViewProps) {
  const { lender_summary } = data;

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-5">
          <h3 className="font-semibold text-slate-900 dark:text-white flex items-center gap-2">
            <Building2 className="w-5 h-5 text-sky-700" />
            {title}
          </h3>
          <span className="text-xs px-3 py-1 rounded-full bg-sky-50 dark:bg-sky-950 text-sky-800 dark:text-sky-200 border border-sky-200 dark:border-sky-800 font-medium">
            Human-in-the-Loop Underwriting
          </span>
        </div>

        <p className="text-xs text-slate-500 dark:text-slate-400 mb-5">
          {lender_summary.decision_framing}
        </p>

        <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 mb-6">
          <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-4">
            <div className="text-xs text-slate-500 flex items-center">
              Risk Band
              <ExplainTooltip text="Low (>=720), Medium (560-719), High (<560)." />
            </div>
            <div className="text-2xl font-bold text-slate-900 dark:text-white mt-1">
              {data.risk_band}
            </div>
          </div>

          <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-4">
            <div className="text-xs text-slate-500 flex items-center">
              Recommended Limit
              <ExplainTooltip text="Suggested initial credit line based on risk tier, balance cushion, and confidence." />
            </div>
            <div className="text-2xl font-bold text-teal-700 dark:text-teal-300 mt-1">
              ₹{lender_summary.recommended_limit_inr.toLocaleString("en-IN")}
            </div>
          </div>

          <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-4">
            <div className="text-xs text-slate-500 flex items-center">
              Suggested Tenure
              <ExplainTooltip text="Recommended repayment duration in months." />
            </div>
            <div className="text-2xl font-bold text-slate-900 dark:text-white mt-1">
              {lender_summary.recommended_tenure_months} mo
            </div>
          </div>

          <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-4">
            <div className="text-xs text-slate-500 flex items-center">
              Model Confidence
              <ExplainTooltip text="Confidence derived from transaction history length and volume." />
            </div>
            <div className="text-2xl font-bold text-slate-900 dark:text-white mt-1">
              {lender_summary.confidence}
            </div>
          </div>
        </div>

        <div>
          <h4 className="text-sm font-semibold text-slate-800 dark:text-slate-100 mb-2.5">
            Key Risk Flags
          </h4>
          {lender_summary.risk_flags.length === 0 ? (
            <div className="flex items-center gap-2 text-sm text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/30 p-3.5 rounded-xl">
              <CheckCircle className="w-4 h-4 shrink-0" />
              No major cash-flow or bill-payment risk flags triggered.
            </div>
          ) : (
            <ul className="space-y-2">
              {lender_summary.risk_flags.map((flag, i) => (
                <li
                  key={i}
                  className="flex items-center gap-2.5 text-sm text-amber-900 dark:text-amber-200 bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800/60 p-3 rounded-xl"
                >
                  <AlertCircle className="w-4 h-4 shrink-0 text-amber-600" />
                  {flag}
                </li>
              ))}
            </ul>
          )}
        </div>

        {lender_summary.adverse_action_notice && (
          <div className="mt-5 rounded-xl border border-rose-200 dark:border-rose-800 bg-rose-50 dark:bg-rose-950/30 p-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-rose-900 dark:text-rose-200 mb-1">
              <FileWarning className="w-4 h-4" />
              Adverse-Action Explanation (Low Score Support)
            </div>
            <p className="text-xs sm:text-sm text-rose-800 dark:text-rose-200 leading-relaxed">
              {lender_summary.adverse_action_notice}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
