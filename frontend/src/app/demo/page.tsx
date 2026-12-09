"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Moon, Sun, ArrowLeft, Globe, Loader2 } from "lucide-react";
import {
  api,
  type AuditLogItem,
  type FairnessReport,
  type LangCode,
  type PersonaSummary,
  type ScoreResponse,
  type UploadResponse,
} from "@/lib/api";
import { UI_TEXT } from "@/lib/i18n";
import { PersonaSelector } from "@/components/PersonaSelector";
import { ConsentScreen } from "@/components/ConsentScreen";
import { ScoreDashboard } from "@/components/ScoreDashboard";
import { WhatIfSimulator } from "@/components/WhatIfSimulator";
import { LenderView } from "@/components/LenderView";
import { AuditLogTable } from "@/components/AuditLogTable";
import { FairnessPanel } from "@/components/FairnessPanel";
import { ScoreAssistant } from "@/components/ScoreAssistant";

type Step = "select" | "consent" | "workspace";
type Tab = "applicant" | "simulator" | "lender" | "audit" | "fairness";

export default function DemoPage() {
  const [dark, setDark] = useState(false);
  const [lang, setLang] = useState<LangCode>("en");
  const [step, setStep] = useState<Step>("select");
  const [tab, setTab] = useState<Tab>("applicant");

  const [personas, setPersonas] = useState<PersonaSummary[]>([]);
  const [selectedPersonaId, setSelectedPersonaId] = useState<string | null>(null);
  const [uploadedProfile, setUploadedProfile] = useState<UploadResponse | null>(null);

  const [scoreData, setScoreData] = useState<ScoreResponse | null>(null);
  const [auditLogs, setAuditLogs] = useState<AuditLogItem[]>([]);
  const [fairness, setFairness] = useState<FairnessReport | null>(null);

  const [loading, setLoading] = useState(false);
  const [auditLoading, setAuditLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const t = UI_TEXT[lang];

  useEffect(() => {
    api
      .getPersonas()
      .then(setPersonas)
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load personas"));
    api.getFairness().then(setFairness).catch(() => {});
    api.getAudit().then(setAuditLogs).catch(() => {});
  }, []);

  const refreshAudit = async () => {
    setAuditLoading(true);
    try {
      const logs = await api.getAudit();
      setAuditLogs(logs);
    } finally {
      setAuditLoading(false);
    }
  };

  const handleSelectPersona = (id: string) => {
    setSelectedPersonaId(id);
    setUploadedProfile(null);
    setError(null);
    setStep("consent");
  };

  const handleUploaded = (up: UploadResponse) => {
    setUploadedProfile(up);
    setSelectedPersonaId(null);
    setError(null);
    setStep("consent");
  };

  const computeScore = async (targetLang: LangCode = lang) => {
    setLoading(true);
    setError(null);
    try {
      let res: ScoreResponse;
      if (selectedPersonaId) {
        res = await api.scorePersona(selectedPersonaId, true, targetLang);
      } else if (uploadedProfile) {
        res = await api.scoreFeatures(
          uploadedProfile.user_ref,
          uploadedProfile.features,
          true,
          targetLang
        );
      } else {
        throw new Error("No profile selected.");
      }
      setScoreData(res);
      setStep("workspace");
      refreshAudit();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Scoring failed");
    } finally {
      setLoading(false);
    }
  };

  const handleLangChange = (newLang: LangCode) => {
    setLang(newLang);
    if (step === "workspace" && scoreData) {
      computeScore(newLang);
    }
  };

  const selectedPersonaName =
    personas.find((p) => p.id === selectedPersonaId)?.name ||
    (uploadedProfile ? `Uploaded CSV (${uploadedProfile.user_ref})` : "Applicant");

  return (
    <div className={dark ? "dark" : ""}>
      <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100 transition-colors">
        {/* Synthetic Data Banner */}
        <div className="bg-amber-50 dark:bg-amber-950/60 border-b border-amber-200 dark:border-amber-900 px-4 py-2 text-center text-xs font-medium text-amber-900 dark:text-amber-200">
          {t.disclaimer}
        </div>

        {/* Navbar */}
        <header className="border-b border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 sticky top-0 z-30 print:hidden">
          <div className="max-w-6xl mx-auto px-4 sm:px-6 py-3.5 flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <Link href="/" className="flex items-center gap-2 font-bold text-lg text-slate-900 dark:text-white">
                <span className="w-8 h-8 rounded-xl bg-teal-700 text-white flex items-center justify-center text-sm font-bold">
                  S
                </span>
                {t.brand}
              </Link>
              {step !== "select" && (
                <button
                  type="button"
                  onClick={() => {
                    setStep("select");
                    setTab("applicant");
                  }}
                  className="inline-flex items-center gap-1 text-xs font-medium px-2.5 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 hover:bg-slate-200 dark:hover:bg-slate-700 cursor-pointer"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  Switch Profile
                </button>
              )}
            </div>

            <div className="flex items-center gap-2">
              <div className="inline-flex items-center gap-1 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-2.5 py-1.5 text-xs">
                <Globe className="w-3.5 h-3.5 text-teal-600" />
                <select
                  aria-label="Language"
                  value={lang}
                  onChange={(e) => handleLangChange(e.target.value as LangCode)}
                  className="bg-transparent font-medium focus:outline-none cursor-pointer"
                >
                  <option value="en" className="text-slate-900">English</option>
                  <option value="hi" className="text-slate-900">हिन्दी (Hindi)</option>
                  <option value="te" className="text-slate-900">తెలుగు (Telugu)</option>
                </select>
              </div>

              <button
                type="button"
                onClick={() => setDark((d) => !d)}
                aria-label="Toggle dark mode"
                className="p-2 rounded-xl border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 cursor-pointer"
              >
                {dark ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-slate-600" />}
              </button>
            </div>
          </div>
        </header>

        <main className="max-w-6xl mx-auto px-4 sm:px-6 py-8">
          {error && (
            <div className="mb-6 rounded-xl border border-rose-200 bg-rose-50 text-rose-800 px-4 py-3 text-sm">
              {error}
            </div>
          )}

          {step === "select" && (
            <div className="space-y-6">
              <div>
                <h1 className="text-2xl font-bold text-slate-900 dark:text-white">{t.chooseProfile}</h1>
                <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
                  Pick one of our 3 synthetic thin-file personas or upload a custom transaction CSV.
                </p>
              </div>
              {personas.length === 0 ? (
                <div className="flex items-center gap-2 text-sm text-slate-500 py-12 justify-center">
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Loading demo profiles...
                </div>
              ) : (
                <PersonaSelector
                  personas={personas}
                  selectedId={selectedPersonaId}
                  onSelectPersona={handleSelectPersona}
                  onUploaded={handleUploaded}
                />
              )}
            </div>
          )}

          {step === "consent" && (
            <ConsentScreen
              profileName={selectedPersonaName}
              onConsent={() => computeScore(lang)}
              onBack={() => setStep("select")}
              loading={loading}
              title={t.consentTitle}
              buttonLabel={t.consentBtn}
            />
          )}

          {step === "workspace" && scoreData && (
            <div className="space-y-6">
              {/* Navigation Tabs */}
              <nav className="flex flex-wrap gap-2 border-b border-slate-200 dark:border-slate-800 pb-3 print:hidden">
                {(
                  [
                    ["applicant", t.applicantTab],
                    ["simulator", t.simulatorTab],
                    ["lender", t.lenderTab],
                    ["audit", t.auditTab],
                    ["fairness", t.fairnessTab],
                  ] as [Tab, string][]
                ).map(([key, label]) => (
                  <button
                    key={key}
                    type="button"
                    onClick={() => setTab(key)}
                    className={`px-4 py-2 rounded-xl text-xs sm:text-sm font-medium transition-colors cursor-pointer ${
                      tab === key
                        ? "bg-teal-700 text-white shadow-sm"
                        : "bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-800"
                    }`}
                  >
                    {label}
                  </button>
                ))}
              </nav>

              {tab === "applicant" && (
                <div className="space-y-6">
                  <ScoreDashboard
                    data={scoreData}
                    auditHistory={auditLogs}
                    labels={{
                      scoreLabel: t.scoreLabel,
                      topPositive: t.topPositive,
                      topNegative: t.topNegative,
                    }}
                  />
                  <ScoreAssistant data={scoreData} />
                </div>
              )}

              {tab === "simulator" && (
                <WhatIfSimulator
                  baseFeatures={scoreData.features}
                  baseScore={scoreData.score}
                  roadmap={scoreData.roadmap}
                  lang={lang}
                  simTitle={t.simTitle}
                  roadmapTitle={t.roadmapTitle}
                />
              )}

              {tab === "lender" && <LenderView data={scoreData} title={t.lenderTitle} />}

              {tab === "audit" && (
                <AuditLogTable
                  items={auditLogs}
                  loading={auditLoading}
                  onRefresh={refreshAudit}
                  title={t.auditTitle}
                />
              )}

              {tab === "fairness" && <FairnessPanel report={fairness} title={t.fairnessTitle} />}
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
