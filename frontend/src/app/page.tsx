import Link from "next/link";
import { ArrowRight, ShieldCheck, Sliders, Scale, Sparkles } from "lucide-react";

export default function LandingPage() {
  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-b from-slate-50 via-teal-50/30 to-slate-50 text-slate-900">
      {/* Top Disclaimer */}
      <div className="bg-amber-50 border-b border-amber-200 px-4 py-2 text-center text-xs font-medium text-amber-900">
        Prototype trained on synthetic data. Not a real credit decision.
      </div>

      {/* Header */}
      <header className="max-w-6xl w-full mx-auto px-6 py-5 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-teal-700 text-white flex items-center justify-center font-bold text-lg shadow-sm">
            S
          </div>
          <span className="font-bold text-xl tracking-tight text-slate-900">ScoreSetu</span>
        </div>
        <Link
          href="/demo"
          className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-teal-700 text-white text-sm font-semibold hover:bg-teal-800 transition-colors"
        >
          Try Demo <ArrowRight className="w-4 h-4" />
        </Link>
      </header>

      {/* Hero */}
      <main className="flex-1 max-w-6xl w-full mx-auto px-6 py-12 sm:py-20 flex flex-col items-center text-center">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-teal-100/80 text-teal-900 text-xs font-semibold mb-6">
          <Sparkles className="w-3.5 h-3.5" />
          100% Offline • Explainable ML + SHAP • EN / HI / TE
        </div>

        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-slate-900 max-w-3xl leading-tight">
          Fair, explainable credit scores for{" "}
          <span className="text-teal-700">thin-file</span> India.
        </h1>

        <p className="mt-5 text-base sm:text-lg text-slate-600 max-w-2xl leading-relaxed">
          Score students, gig delivery workers, and Kirana shopkeepers using UPI cash-flow regularity and bill timeliness — with plain-language reasons and a live path to improve.
        </p>

        <div className="mt-8 flex flex-wrap items-center justify-center gap-4">
          <Link
            href="/demo"
            className="inline-flex items-center gap-2 px-7 py-3.5 rounded-2xl bg-teal-700 text-white text-base font-semibold hover:bg-teal-800 shadow-md transition-all"
          >
            Try Demo <ArrowRight className="w-5 h-5" />
          </Link>
        </div>

        {/* Feature Cards */}
        <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-6 text-left w-full">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="p-2.5 rounded-xl bg-teal-50 text-teal-700 w-fit mb-4">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <h3 className="font-semibold text-slate-900 mb-1.5">Plain-Language SHAP</h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              Every 300–900 score comes with top 3 positive and negative point drivers in English, Hindi, or Telugu, plus honest thin-file confidence.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="p-2.5 rounded-xl bg-sky-50 text-sky-700 w-fit mb-4">
              <Sliders className="w-5 h-5" />
            </div>
            <h3 className="font-semibold text-slate-900 mb-1.5">Live What-If Simulator</h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              Applicants test how paying bills earlier or raising their balance cushion changes their score in real time, paired with a 3-step roadmap.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <div className="p-2.5 rounded-xl bg-emerald-50 text-emerald-700 w-fit mb-4">
              <Scale className="w-5 h-5" />
            </div>
            <h3 className="font-semibold text-slate-900 mb-1.5">Lender Governance & Fairness</h3>
            <p className="text-sm text-slate-600 leading-relaxed">
              Human-in-the-loop loan limits, adverse-action notices, full scoring audit trail, and group parity checks across gender, region, and occupation.
            </p>
          </div>
        </div>
      </main>
    </div>
  );
}
