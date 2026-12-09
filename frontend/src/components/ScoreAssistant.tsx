"use client";

import { useState } from "react";
import { MessageSquare, Send } from "lucide-react";
import type { ScoreResponse } from "@/lib/api";

interface ScoreAssistantProps {
  data: ScoreResponse;
}

export function ScoreAssistant({ data }: ScoreAssistantProps) {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<{ role: "user" | "bot"; text: string }[]>([
    {
      role: "bot",
      text: `Ask me about your score (${data.score}/900), e.g. "Why did my score get ${data.score}?" or "How can I improve fastest?"`,
    },
  ]);

  const answerQuestion = (q: string) => {
    const lower = q.toLowerCase();
    if (lower.includes("improve") || lower.includes("raise") || lower.includes("increase") || lower.includes("faster")) {
      const top = data.roadmap[0];
      return `Your highest-impact next step is "${top.title}" (+${top.estimated_gain} pts over ${top.horizon}). ${top.description}`;
    }
    if (lower.includes("limit") || lower.includes("loan") || lower.includes("lender")) {
      return `Based on your ${data.risk_band} risk tier and ${data.confidence} confidence, the suggested limit is ₹${data.lender_summary.recommended_limit_inr.toLocaleString("en-IN")} for ${data.lender_summary.recommended_tenure_months} months.`;
    }
    const pos = data.top_positive[0]?.explanation ?? "steady transaction activity";
    const neg = data.top_negative[0]?.explanation ?? "no major negative drivers";
    return `Your score is ${data.score} (${data.risk_band} Risk, baseline ${data.base_score}). Top positive driver: ${pos} Main drag: ${neg}`;
  };

  const handleSend = (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim()) return;
    const q = question.trim();
    const a = answerQuestion(q);
    setMessages((prev) => [...prev, { role: "user", text: q }, { role: "bot", text: a }]);
    setQuestion("");
  };

  return (
    <div className="rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 p-5 shadow-sm print:hidden">
      <h3 className="font-semibold text-sm text-slate-900 dark:text-white flex items-center gap-2 mb-3">
        <MessageSquare className="w-4 h-4 text-teal-600" />
        Offline Score Assistant (Grounded in Your Data)
      </h3>
      <div className="space-y-2 max-h-44 overflow-y-auto mb-3 pr-1">
        {messages.map((m, i) => (
          <div
            key={i}
            className={`text-xs sm:text-sm p-2.5 rounded-xl ${
              m.role === "user"
                ? "bg-teal-600 text-white ml-8"
                : "bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-200 mr-8"
            }`}
          >
            {m.text}
          </div>
        ))}
      </div>
      <form onSubmit={handleSend} className="flex gap-2">
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder='Ask "Why did my score get this?" or "How to improve?"'
          className="flex-1 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-3 py-2 text-xs sm:text-sm focus:outline-none focus:ring-2 focus:ring-teal-500"
        />
        <button
          type="submit"
          className="px-3.5 py-2 rounded-xl bg-teal-700 text-white text-xs font-medium hover:bg-teal-800 inline-flex items-center gap-1 cursor-pointer"
        >
          <Send className="w-3.5 h-3.5" />
          Ask
        </button>
      </form>
    </div>
  );
}
