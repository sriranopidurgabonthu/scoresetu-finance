"use client";

import { useState } from "react";
import { ShieldCheck, Lock, EyeOff, CheckCircle2 } from "lucide-react";

interface ConsentScreenProps {
  profileName: string;
  onConsent: () => void;
  onBack: () => void;
  loading: boolean;
  title: string;
  buttonLabel: string;
}

export function ConsentScreen({
  profileName,
  onConsent,
  onBack,
  loading,
  title,
  buttonLabel,
}: ConsentScreenProps) {
  const [checked, setChecked] = useState(false);

  return (
    <div className="max-w-2xl mx-auto rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 sm:p-8 shadow-sm">
      <div className="flex items-center gap-3 mb-4">
        <div className="p-2.5 rounded-xl bg-teal-50 dark:bg-teal-950 text-teal-700 dark:text-teal-300">
          <ShieldCheck className="w-6 h-6" />
        </div>
        <div>
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">{title}</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Applicant: <span className="font-medium text-slate-700 dark:text-slate-200">{profileName}</span>
          </p>
        </div>
      </div>

      <p className="text-sm text-slate-600 dark:text-slate-300 mb-5 leading-relaxed">
        Before computing your ScoreSetu creditworthiness estimate, please review exactly what alternative data is analyzed and why:
      </p>

      <div className="space-y-3 mb-6">
        <div className="flex items-start gap-3 p-3.5 rounded-xl bg-slate-50 dark:bg-slate-800/60">
          <CheckCircle2 className="w-4 h-4 text-emerald-600 mt-0.5 shrink-0" />
          <div className="text-xs sm:text-sm text-slate-700 dark:text-slate-200">
            <span className="font-semibold">Income & Cash-Flow Patterns:</span> Monthly inflow regularity, gaps between payouts, and weekly net cash-flow stability.
          </div>
        </div>
        <div className="flex items-start gap-3 p-3.5 rounded-xl bg-slate-50 dark:bg-slate-800/60">
          <CheckCircle2 className="w-4 h-4 text-emerald-600 mt-0.5 shrink-0" />
          <div className="text-xs sm:text-sm text-slate-700 dark:text-slate-200">
            <span className="font-semibold">Bill & Rent Timeliness:</span> Whether utility, phone, and rent payments occur on or before due dates.
          </div>
        </div>
        <div className="flex items-start gap-3 p-3.5 rounded-xl bg-slate-50 dark:bg-slate-800/60">
          <CheckCircle2 className="w-4 h-4 text-emerald-600 mt-0.5 shrink-0" />
          <div className="text-xs sm:text-sm text-slate-700 dark:text-slate-200">
            <span className="font-semibold">Balance Cushion & Expense Ratio:</span> Average/minimum balance and share of income spent vs. saved.
          </div>
        </div>
        <div className="flex items-start gap-3 p-3.5 rounded-xl bg-sky-50 dark:bg-sky-950/40 border border-sky-100 dark:border-sky-900">
          <EyeOff className="w-4 h-4 text-sky-700 dark:text-sky-300 mt-0.5 shrink-0" />
          <div className="text-xs sm:text-sm text-sky-900 dark:text-sky-200">
            <span className="font-semibold">Privacy Guarantee:</span> Raw account numbers and UPI IDs are masked (last 4 digits only) and never logged.
          </div>
        </div>
      </div>

      <label className="flex items-start gap-3 cursor-pointer mb-6 select-none">
        <input
          type="checkbox"
          checked={checked}
          onChange={(e) => setChecked(e.target.checked)}
          className="mt-1 h-4 w-4 rounded border-slate-300 text-teal-600 focus:ring-teal-500"
        />
        <span className="text-sm text-slate-700 dark:text-slate-200">
          I understand this is a synthetic-data decision-support prototype and consent to analyzing the above cash-flow features.
        </span>
      </label>

      <div className="flex items-center justify-between gap-3">
        <button
          type="button"
          onClick={onBack}
          className="px-4 py-2.5 rounded-xl border border-slate-200 dark:border-slate-700 text-sm font-medium text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800 cursor-pointer"
        >
          Back
        </button>
        <button
          type="button"
          disabled={!checked || loading}
          onClick={onConsent}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-teal-700 text-white text-sm font-semibold hover:bg-teal-800 disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
        >
          <Lock className="w-4 h-4" />
          {loading ? "Scoring..." : buttonLabel}
        </button>
      </div>
    </div>
  );
}
