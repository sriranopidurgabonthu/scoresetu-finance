"use client";

import { useEffect, useState } from "react";
import { Sliders, RotateCcw, ArrowRight, Sparkles } from "lucide-react";
import type { FeatureVector, LangCode, RoadmapAction, SimulateResponse } from "@/lib/api";
import { api } from "@/lib/api";
import { ExplainTooltip } from "./ExplainTooltip";

interface WhatIfSimulatorProps {
  baseFeatures: FeatureVector;
  baseScore: number;
  roadmap: RoadmapAction[];
  lang: LangCode;
  simTitle: string;
  roadmapTitle: string;
}

export function WhatIfSimulator({
  baseFeatures,
  baseScore,
  roadmap,
  lang,
  simTitle,
  roadmapTitle,
}: WhatIfSimulatorProps) {
  const [billRatio, setBillRatio] = useState(baseFeatures.bill_timeliness_ratio);
  const [minBal, setMinBal] = useState(Math.max(0, Math.round(baseFeatures.min_monthly_balance)));
  const [expRatio, setExpRatio] = useState(Math.min(1.3, baseFeatures.expense_to_income_ratio));
  const [incCv, setIncCv] = useState(Math.min(0.8, baseFeatures.income_regularity_cv));
  const [lowDays, setLowDays] = useState(Math.min(60, baseFeatures.low_balance_days));
  const [simResult, setSimResult] = useState<SimulateResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const reset = () => {
    setBillRatio(baseFeatures.bill_timeliness_ratio);
    setMinBal(Math.max(0, Math.round(baseFeatures.min_monthly_balance)));
    setExpRatio(Math.min(1.3, baseFeatures.expense_to_income_ratio));
    setIncCv(Math.min(0.8, baseFeatures.income_regularity_cv));
    setLowDays(Math.min(60, baseFeatures.low_balance_days));
  };

  useEffect(() => {
    reset();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [baseFeatures]);

  useEffect(() => {
    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const res = await api.simulate(
          baseFeatures,
          {
            bill_timeliness_ratio: billRatio,
            min_monthly_balance: minBal,
            expense_to_income_ratio: expRatio,
            income_regularity_cv: incCv,
            low_balance_days: lowDays,
          },
          lang
        );
        setSimResult(res);
      } catch {
        // keep previous simulation on transient error
      } finally {
        setLoading(false);
      }
    }, 120);
    return () => clearTimeout(timer);
  }, [billRatio, minBal, expRatio, incCv, lowDays, baseFeatures, lang]);

  const currentScore = simResult?.simulated_score ?? baseScore;
  const delta = currentScore - baseScore;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Live Sliders */}
        <div className="lg:col-span-2 rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 shadow-sm space-y-5">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-slate-900 dark:text-white flex items-center gap-2">
              <Sliders className="w-4 h-4 text-teal-600" />
              {simTitle}
            </h3>
            <button
              type="button"
              onClick={reset}
              className="inline-flex items-center gap-1 text-xs font-medium text-slate-600 dark:text-slate-300 hover:text-slate-900 cursor-pointer"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              Reset
            </button>
          </div>

          <div className="space-y-4">
            <div>
              <div className="flex justify-between text-xs font-medium mb-1">
                <span className="text-slate-700 dark:text-slate-200 flex items-center">
                  On-Time Bill & Rent Ratio
                  <ExplainTooltip text="Pay utility and rent bills on or before due date." />
                </span>
                <span className="font-mono text-teal-700 dark:text-teal-300">{Math.round(billRatio * 100)}%</span>
              </div>
              <input
                type="range"
                min={0.2}
                max={1.0}
                step={0.02}
                value={billRatio}
                onChange={(e) => setBillRatio(parseFloat(e.target.value))}
                className="w-full accent-teal-600"
              />
            </div>

            <div>
              <div className="flex justify-between text-xs font-medium mb-1">
                <span className="text-slate-700 dark:text-slate-200 flex items-center">
                  Minimum Monthly Balance Cushion
                  <ExplainTooltip text="Lowest balance maintained during the month." />
                </span>
                <span className="font-mono text-teal-700 dark:text-teal-300">₹{minBal.toLocaleString("en-IN")}</span>
              </div>
              <input
                type="range"
                min={0}
                max={12000}
                step={250}
                value={minBal}
                onChange={(e) => setMinBal(parseInt(e.target.value, 10))}
                className="w-full accent-teal-600"
              />
            </div>

            <div>
              <div className="flex justify-between text-xs font-medium mb-1">
                <span className="text-slate-700 dark:text-slate-200 flex items-center">
                  Expense-to-Income Ratio
                  <ExplainTooltip text="Share of monthly income spent. Lowering this raises savings rate." />
                </span>
                <span className="font-mono text-teal-700 dark:text-teal-300">{Math.round(expRatio * 100)}%</span>
              </div>
              <input
                type="range"
                min={0.35}
                max={1.3}
                step={0.02}
                value={expRatio}
                onChange={(e) => setExpRatio(parseFloat(e.target.value))}
                className="w-full accent-teal-600"
              />
            </div>

            <div>
              <div className="flex justify-between text-xs font-medium mb-1">
                <span className="text-slate-700 dark:text-slate-200 flex items-center">
                  Income Volatility (CV)
                  <ExplainTooltip text="Lower CV means steadier monthly inflows." />
                </span>
                <span className="font-mono text-teal-700 dark:text-teal-300">{incCv.toFixed(2)}</span>
              </div>
              <input
                type="range"
                min={0.05}
                max={0.8}
                step={0.02}
                value={incCv}
                onChange={(e) => setIncCv(parseFloat(e.target.value))}
                className="w-full accent-teal-600"
              />
            </div>

            <div>
              <div className="flex justify-between text-xs font-medium mb-1">
                <span className="text-slate-700 dark:text-slate-200 flex items-center">
                  Days Below ₹500 Balance
                  <ExplainTooltip text="Fewer days near zero balance reduces liquidity risk." />
                </span>
                <span className="font-mono text-teal-700 dark:text-teal-300">{lowDays} days</span>
              </div>
              <input
                type="range"
                min={0}
                max={60}
                step={1}
                value={lowDays}
                onChange={(e) => setLowDays(parseInt(e.target.value, 10))}
                className="w-full accent-teal-600"
              />
            </div>
          </div>
        </div>

        {/* Live Simulated Score Card */}
        <div className="rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 shadow-sm flex flex-col items-center justify-center text-center">
          <div className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">
            Simulated Score
          </div>
          <div className="text-5xl font-bold text-slate-900 dark:text-white">
            {currentScore}
          </div>
          <div
            className={`mt-3 px-3 py-1 rounded-full text-sm font-semibold ${
              delta > 0
                ? "bg-emerald-100 text-emerald-800"
                : delta < 0
                ? "bg-rose-100 text-rose-800"
                : "bg-slate-100 text-slate-700"
            }`}
          >
            {delta > 0 ? `+${delta}` : delta} pts vs current ({baseScore})
          </div>
          <p className="text-xs text-slate-500 mt-3">
            {loading ? "Recalculating..." : `Projected Risk Band: ${simResult?.risk_band ?? "—"}`}
          </p>
        </div>
      </div>

      {/* Personalized 3-Step Improvement Roadmap */}
      <div className="rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 shadow-sm">
        <h3 className="font-semibold text-slate-900 dark:text-white flex items-center gap-2 mb-4">
          <Sparkles className="w-4 h-4 text-teal-600" />
          {roadmapTitle}
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {roadmap.map((item, idx) => (
            <div
              key={item.action_id}
              className="rounded-xl border border-slate-200 dark:border-slate-700 p-4 bg-slate-50/70 dark:bg-slate-800/40 flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold text-teal-700 dark:text-teal-300">
                    Action #{idx + 1}
                  </span>
                  <span className="text-xs font-mono font-semibold px-2 py-0.5 rounded-md bg-emerald-100 text-emerald-800">
                    +{item.estimated_gain} pts
                  </span>
                </div>
                <h4 className="font-semibold text-sm text-slate-900 dark:text-white mb-1.5">
                  {item.title}
                </h4>
                <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                  {item.description}
                </p>
              </div>
              <div className="mt-3 pt-2.5 border-t border-slate-200/70 dark:border-slate-700 flex items-center justify-between text-xs text-slate-500">
                <span>Time Horizon</span>
                <span className="font-medium text-slate-700 dark:text-slate-200 flex items-center gap-1">
                  {item.horizon} <ArrowRight className="w-3 h-3" />
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
