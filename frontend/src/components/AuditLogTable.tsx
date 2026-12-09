"use client";

import { RefreshCw, ClipboardList } from "lucide-react";
import type { AuditLogItem } from "@/lib/api";

interface AuditLogTableProps {
  items: AuditLogItem[];
  loading: boolean;
  onRefresh: () => void;
  title: string;
}

export function AuditLogTable({ items, loading, onRefresh, title }: AuditLogTableProps) {
  return (
    <div className="rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-6 shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <h3 className="font-semibold text-slate-900 dark:text-white flex items-center gap-2">
          <ClipboardList className="w-5 h-5 text-teal-600" />
          {title}
        </h3>
        <button
          type="button"
          onClick={onRefresh}
          disabled={loading}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border border-slate-200 dark:border-slate-700 text-xs font-medium text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800 cursor-pointer"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
          Refresh
        </button>
      </div>

      {items.length === 0 ? (
        <p className="text-sm text-slate-500 py-8 text-center">
          No scoring events recorded yet. Score a persona or CSV to populate the audit trail.
        </p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs sm:text-sm">
            <thead>
              <tr className="border-b border-slate-200 dark:border-slate-700 text-slate-500">
                <th className="py-2.5 pr-4 font-medium">ID</th>
                <th className="py-2.5 pr-4 font-medium">Timestamp (UTC)</th>
                <th className="py-2.5 pr-4 font-medium">Applicant Ref</th>
                <th className="py-2.5 pr-4 font-medium">Source</th>
                <th className="py-2.5 pr-4 font-medium">Score</th>
                <th className="py-2.5 pr-4 font-medium">Risk Band</th>
                <th className="py-2.5 pr-4 font-medium">Confidence</th>
                <th className="py-2.5 font-medium">Model</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
              {items.map((row) => (
                <tr key={row.id} className="hover:bg-slate-50/70 dark:hover:bg-slate-800/40">
                  <td className="py-2.5 pr-4 font-mono text-slate-500">#{row.id}</td>
                  <td className="py-2.5 pr-4 font-mono text-xs text-slate-600 dark:text-slate-300">
                    {row.timestamp.slice(0, 19).replace("T", " ")}
                  </td>
                  <td className="py-2.5 pr-4 font-medium text-slate-800 dark:text-slate-100">
                    {row.user_ref}
                  </td>
                  <td className="py-2.5 pr-4 capitalize text-slate-600 dark:text-slate-300">
                    {row.source_type.replace("_", " ")}
                  </td>
                  <td className="py-2.5 pr-4 font-bold text-slate-900 dark:text-white">
                    {row.score}
                  </td>
                  <td className="py-2.5 pr-4">
                    <span
                      className={`px-2 py-0.5 rounded-full text-xs font-semibold ${
                        row.risk_band === "Low"
                          ? "bg-emerald-100 text-emerald-800"
                          : row.risk_band === "Medium"
                          ? "bg-amber-100 text-amber-800"
                          : "bg-rose-100 text-rose-800"
                      }`}
                    >
                      {row.risk_band}
                    </span>
                  </td>
                  <td className="py-2.5 pr-4 text-slate-600 dark:text-slate-300">{row.confidence}</td>
                  <td className="py-2.5 font-mono text-xs text-slate-500">{row.model_version}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
