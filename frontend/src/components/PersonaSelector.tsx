"use client";

import { useState } from "react";
import { Upload, UserCheck, Briefcase, Store, GraduationCap, FileSpreadsheet, Download } from "lucide-react";
import type { PersonaSummary, UploadResponse } from "@/lib/api";
import { api } from "@/lib/api";

interface PersonaSelectorProps {
  personas: PersonaSummary[];
  selectedId: string | null;
  onSelectPersona: (id: string) => void;
  onUploaded: (upload: UploadResponse) => void;
}

const PERSONA_ICONS: Record<string, React.ReactNode> = {
  student: <GraduationCap className="w-5 h-5 text-sky-600" />,
  gig_worker: <Briefcase className="w-5 h-5 text-emerald-600" />,
  kirana_owner: <Store className="w-5 h-5 text-teal-600" />,
};

const SAMPLE_CSV = `date,amount,direction,category,counterparty_type,due_date
2026-06-01,18000,credit,income,employer_upi,
2026-06-05,5500,debit,rent,landlord_upi,2026-06-05
2026-06-14,1100,debit,utility,utility_biller,2026-06-14
2026-06-20,1250,debit,food,local_merchant,
2026-07-01,18500,credit,income,employer_upi,
2026-07-05,5500,debit,rent,landlord_upi,2026-07-05
2026-07-16,1200,debit,utility,utility_biller,2026-07-14
2026-08-01,18000,credit,income,employer_upi,
2026-08-05,5500,debit,rent,landlord_upi,2026-08-05
2026-08-14,1050,debit,utility,utility_biller,2026-08-14
2026-09-01,19000,credit,income,employer_upi,
2026-09-05,5500,debit,rent,landlord_upi,2026-09-05
2026-09-14,1150,debit,utility,utility_biller,2026-09-14
`;

export function PersonaSelector({
  personas,
  selectedId,
  onSelectPersona,
  onUploaded,
}: PersonaSelectorProps) {
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const handleFile = async (file: File) => {
    setUploadError(null);
    setUploading(true);
    try {
      const res = await api.uploadCsv(file);
      onUploaded(res);
    } catch (err) {
      setUploadError(err instanceof Error ? err.message : "Failed to upload CSV");
    } finally {
      setUploading(false);
    }
  };

  const downloadSample = () => {
    const blob = new Blob([SAMPLE_CSV], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "scoresetu_sample_transactions.csv";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {personas.map((p) => {
          const isSelected = selectedId === p.id;
          return (
            <button
              key={p.id}
              type="button"
              onClick={() => onSelectPersona(p.id)}
              className={`text-left rounded-2xl border p-5 transition-all cursor-pointer ${
                isSelected
                  ? "border-teal-600 bg-teal-50/70 dark:bg-teal-950/40 ring-2 ring-teal-500/30 shadow-sm"
                  : "border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 hover:border-teal-400 hover:shadow-sm"
              }`}
            >
              <div className="flex items-center justify-between mb-3">
                <div className="p-2.5 rounded-xl bg-slate-100 dark:bg-slate-800">
                  {PERSONA_ICONS[p.persona_type] || <UserCheck className="w-5 h-5 text-teal-600" />}
                </div>
                <span className="text-xs font-mono px-2.5 py-1 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">
                  Acct {p.masked_account}
                </span>
              </div>
              <h3 className="font-semibold text-slate-900 dark:text-white text-base">{p.name}</h3>
              <p className="text-xs font-medium uppercase tracking-wide text-teal-700 dark:text-teal-400 mt-0.5">
                {p.persona_type.replace("_", " ")} • {p.region}
              </p>
              <p className="text-sm text-slate-600 dark:text-slate-300 mt-2.5 leading-relaxed">
                {p.summary}
              </p>
            </button>
          );
        })}
      </div>

      <div className="rounded-2xl border border-dashed border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div className="flex items-start gap-3">
          <div className="p-2.5 rounded-xl bg-sky-50 dark:bg-sky-950 text-sky-700 dark:text-sky-300">
            <FileSpreadsheet className="w-5 h-5" />
          </div>
          <div>
            <h4 className="font-medium text-slate-900 dark:text-white text-sm">
              Or upload your own transaction CSV
            </h4>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
              Required columns: <code className="font-mono">date, amount, direction, category</code>. Account numbers are automatically stripped.
            </p>
            {uploadError && (
              <p className="text-xs text-rose-600 font-medium mt-1.5">{uploadError}</p>
            )}
          </div>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={downloadSample}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-slate-200 dark:border-slate-700 text-xs font-medium text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800 cursor-pointer"
          >
            <Download className="w-3.5 h-3.5" />
            Sample CSV
          </button>
          <label className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-slate-900 dark:bg-teal-600 text-white text-xs font-medium hover:bg-slate-800 dark:hover:bg-teal-500 cursor-pointer">
            <Upload className="w-3.5 h-3.5" />
            {uploading ? "Validating..." : "Upload CSV"}
            <input
              type="file"
              accept=".csv"
              className="hidden"
              disabled={uploading}
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) handleFile(f);
              }}
            />
          </label>
        </div>
      </div>
    </div>
  );
}
