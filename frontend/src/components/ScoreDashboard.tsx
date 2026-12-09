"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip as RechartsTooltip,
  ResponsiveContainer,
  Cell,
  ReferenceLine,
  LineChart,
  Line,
  CartesianGrid,
} from "recharts";
import { AlertTriangle, TrendingUp, TrendingDown, Printer, Sparkles } from "lucide-react";
import type { AuditLogItem, ScoreResponse } from "@/lib/api";
import { ExplainTooltip } from "./ExplainTooltip";

interface ScoreDashboardProps {
  data: ScoreResponse;
  auditHistory: AuditLogItem[];
  labels: {
    scoreLabel: string;
    topPositive: string;
    topNegative: string;
  };
}

function ScoreGauge({ score, riskBand }: { score: number; riskBand: string }) {
  const pct = Math.max(0, Math.min(1, (score - 300) / 600));
  const angle = -90 + pct * 180;
  const bandColor =
    riskBand === "Low"
      ? "text-emerald-600 bg-emerald-50 border-emerald-200 dark:bg-emerald-950/50 dark:border-emerald-800"
      : riskBand === "Medium"
      ? "text-amber-700 bg-amber-50 border-amber-200 dark:bg-amber-950/50 dark:border-amber-800"
      : "text-rose-700 bg-rose-50 border-rose-200 dark:bg-rose-950/50 dark:border-rose-800";

  return (
    <div className="flex flex-col items-center">
      <div className="relative w-56 h-32">
        <svg viewBox="0 0 200 115" className="w-full h-full">
          <path
            d="M 20 100 A 80 80 0 0 1 180 100"
            fill="none"
            stroke="#e2e8f0"
            strokeWidth="16"
            strokeLinecap="round"
          />
          <path
            d="M 20 100 A 80 80 0 0 1 75 25"
            fill="none"
            stroke="#f43f5e"
            strokeWidth="16"
            strokeLinecap="round"
          />
          <path
            d="M 75 25 A 80 80 0 0 1 135 28"
            fill="none"
            stroke="#f59e0b"
            strokeWidth="16"
          />
          <path
            d="M 135 28 A 80 80 0 0 1 180 100"
            fill="none"
            stroke="#10b981"
            strokeWidth="16"
            strokeLinecap="round"
          />
          <g transform={`translate(100,100) rotate(${angle})`}>
            <line x1="0" y1="0" x2="0" y2="-64" stroke="#0f172a" strokeWidth="3.5" strokeLinecap="round" />
            <circle cx="0" cy="0" r="6" fill="#0f172a" />
          </g>
          <text x="16" y="114" fontSize="10" fill="#64748b">300</text>
          <text x="172" y="114" fontSize="10" fill="#64748b">900</text>
        </svg>
      </div>
      <div className="text-4xl sm:text-5xl font-bold tracking-tight text-slate-900 dark:text-white -mt-2">
        {score}
      </div>
      <span className={`mt-2 px-3 py-1 rounded-full text-xs font-semibold border ${bandColor}`}>
        {riskBand} Risk
      </span>
    </div>
  );
}

export function ScoreDashboard({ data, auditHistory, labels }: ScoreDashboardProps) {
  const chartData = data.all_factors.slice(0, 8).map((f) => ({
    name: f.label.length > 22 ? f.label.slice(0, 20) + "…" : f.label,
    points: f.points,
    fullLabel: f.label,
  }));

  const trendData = [...auditHistory]
    .filter((a) => a.user_ref === data.user_ref)
    .reverse()
    .map((a, idx) => ({
      run: `#${idx + 1}`,
      score: a.score,
    }));

  return (
    <div className="space-y-6">
      {/* Top Hero Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 flex flex-col items-center justify-center shadow-sm">
          <div className="flex items-center text-sm font-medium text-slate-600 dark:text-slate-300 mb-2">
            {labels.scoreLabel}
            <ExplainTooltip text="Mapped from predicted repayment probability on a 300–900 scale. 720+ is Low Risk, 560–719 Medium, below 560 High Risk." />
          </div>
          <ScoreGauge score={data.score} riskBand={data.risk_band} />
          <div className="mt-4 w-full pt-4 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between text-xs text-slate-500">
            <span>
              Baseline: <strong className="text-slate-700 dark:text-slate-200">{data.base_score}</strong>
              <ExplainTooltip text="Population baseline score before applying your specific cash-flow SHAP adjustments." />
            </span>
            <button
              type="button"
              onClick={() => window.print()}
              className="inline-flex items-center gap-1 text-teal-700 dark:text-teal-400 hover:underline cursor-pointer print:hidden"
            >
              <Printer className="w-3.5 h-3.5" />
              Print Report
            </button>
          </div>
        </div>

        {/* Confidence & Key Metrics */}
        <div className="lg:col-span-2 rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 shadow-sm flex flex-col justify-between">
          <div>
            <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
              <div className="flex items-center gap-2">
                <span className="text-sm font-semibold text-slate-800 dark:text-slate-100">
                  Data Confidence:
                </span>
                <span
                  className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                    data.confidence === "High"
                      ? "bg-emerald-100 text-emerald-800"
                      : data.confidence === "Medium"
                      ? "bg-amber-100 text-amber-800"
                      : "bg-rose-100 text-rose-800"
                  }`}
                >
                  {data.confidence}
                </span>
                <ExplainTooltip text="Reflects how many months and transactions were available. Thin files (<2 months or <15 txns) receive Low confidence." />
              </div>
              <span className="text-xs font-mono text-slate-400">{data.user_ref}</span>
            </div>

            {data.confidence === "Low" && (
              <div className="mb-4 flex items-start gap-2.5 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 p-3 text-xs text-amber-900 dark:text-amber-200">
                <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
                <span>{data.confidence_reason}</span>
              </div>
            )}
            {data.confidence !== "Low" && (
              <p className="text-sm text-slate-600 dark:text-slate-300 mb-4">{data.confidence_reason}</p>
            )}
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-3.5">
              <div className="text-xs text-slate-500 flex items-center">
                Bill Timeliness
                <ExplainTooltip text="Share of rent & utility bills paid on or before due date." />
              </div>
              <div className="text-xl font-bold text-slate-900 dark:text-white mt-1">
                {Math.round(data.features.bill_timeliness_ratio * 100)}%
              </div>
            </div>
            <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-3.5">
              <div className="text-xs text-slate-500 flex items-center">
                Avg Balance
                <ExplainTooltip text="Mean monthly running balance across your transaction history." />
              </div>
              <div className="text-xl font-bold text-slate-900 dark:text-white mt-1">
                ₹{Math.round(data.features.avg_monthly_balance).toLocaleString("en-IN")}
              </div>
            </div>
            <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-3.5">
              <div className="text-xs text-slate-500 flex items-center">
                Expense / Income
                <ExplainTooltip text="Total debits divided by total credits. Lower ratios mean higher savings capacity." />
              </div>
              <div className="text-xl font-bold text-slate-900 dark:text-white mt-1">
                {Math.round(data.features.expense_to_income_ratio * 100)}%
              </div>
            </div>
            <div className="rounded-xl bg-slate-50 dark:bg-slate-800/70 p-3.5">
              <div className="text-xs text-slate-500 flex items-center">
                History Depth
                <ExplainTooltip text="Months of transaction history and total transactions analyzed." />
              </div>
              <div className="text-xl font-bold text-slate-900 dark:text-white mt-1">
                {data.features.months_of_data} mo ({data.features.txn_count})
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* SHAP Waterfall Chart & Plain-Language Reasons */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold text-slate-900 dark:text-white flex items-center">
              SHAP Factor Contributions (Points)
              <ExplainTooltip text="Each bar shows how many points a specific financial behavior added to or subtracted from your baseline score." />
            </h3>
          </div>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} layout="vertical" margin={{ left: 10, right: 20 }}>
                <XAxis type="number" tick={{ fontSize: 11 }} />
                <YAxis type="category" dataKey="name" width={135} tick={{ fontSize: 11 }} />
                <ReferenceLine x={0} stroke="#94a3b8" />
                <RechartsTooltip
                  formatter={(val: unknown) => [`${Number(val) >= 0 ? "+" : ""}${val} pts`, "Impact"]}
                />
                <Bar dataKey="points" radius={[4, 4, 4, 4]}>
                  {chartData.map((entry, idx) => (
                    <Cell key={idx} fill={entry.points >= 0 ? "#10b981" : "#f43f5e"} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="space-y-4">
          <div className="rounded-2xl border border-emerald-200 dark:border-emerald-900 bg-emerald-50/40 dark:bg-emerald-950/20 p-5">
            <h3 className="font-semibold text-emerald-900 dark:text-emerald-200 flex items-center gap-2 text-sm mb-3">
              <TrendingUp className="w-4 h-4" />
              {labels.topPositive}
            </h3>
            {data.top_positive.length === 0 ? (
              <p className="text-xs text-slate-500">No strong positive drivers yet.</p>
            ) : (
              <ul className="space-y-2.5">
                {data.top_positive.map((f) => (
                  <li key={f.feature} className="text-sm text-slate-800 dark:text-slate-200 flex items-start justify-between gap-3">
                    <span>{f.explanation}</span>
                    <span className="shrink-0 font-mono text-xs font-semibold text-emerald-700 dark:text-emerald-300 bg-emerald-100 dark:bg-emerald-900/50 px-2 py-0.5 rounded-md">
                      +{f.points}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div className="rounded-2xl border border-rose-200 dark:border-rose-900 bg-rose-50/40 dark:bg-rose-950/20 p-5">
            <h3 className="font-semibold text-rose-900 dark:text-rose-200 flex items-center gap-2 text-sm mb-3">
              <TrendingDown className="w-4 h-4" />
              {labels.topNegative}
            </h3>
            {data.top_negative.length === 0 ? (
              <p className="text-xs text-slate-500">No major negative drivers detected.</p>
            ) : (
              <ul className="space-y-2.5">
                {data.top_negative.map((f) => (
                  <li key={f.feature} className="text-sm text-slate-800 dark:text-slate-200 flex items-start justify-between gap-3">
                    <span>{f.explanation}</span>
                    <span className="shrink-0 font-mono text-xs font-semibold text-rose-700 dark:text-rose-300 bg-rose-100 dark:bg-rose-900/50 px-2 py-0.5 rounded-md">
                      {f.points}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      </div>

      {/* Score History Trend (Nice-to-Have) */}
      {trendData.length > 1 && (
        <div className="rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 shadow-sm">
          <h3 className="font-semibold text-slate-900 dark:text-white text-sm flex items-center gap-2 mb-3">
            <Sparkles className="w-4 h-4 text-teal-600" />
            Score History Trend (Recent Evaluations)
          </h3>
          <div className="h-44 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="run" tick={{ fontSize: 11 }} />
                <YAxis domain={[300, 900]} tick={{ fontSize: 11 }} />
                <RechartsTooltip />
                <Line type="monotone" dataKey="score" stroke="#0d9488" strokeWidth={2.5} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
}
