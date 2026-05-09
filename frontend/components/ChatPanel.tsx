"use client";

import { useState } from "react";
import type { ReactNode } from "react";
import {
  Banknote,
  Gauge,
  MapPinned,
  Search,
  Send,
  ShieldAlert,
  Sparkles
} from "lucide-react";
import { askText, askVoiceTranscript } from "@/lib/api";
import type { RentRadarResponse } from "@/lib/types";
import LoadingState from "./LoadingState";
import ResultCard from "./ResultCard";
import VoiceRecorder from "./VoiceRecorder";

export default function ChatPanel({ examples }: { examples: string[] }) {
  const [message, setMessage] = useState("Is 45k for 2BHK in HSR fair?");
  const [result, setResult] = useState<RentRadarResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submitText(value = message) {
    const clean = value.trim();
    if (!clean) return;
    setLoading(true);
    setError(null);
    try {
      const response = await askText(clean);
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to reach Hermes.");
    } finally {
      setLoading(false);
    }
  }

  async function submitVoice(transcript: string) {
    const clean = transcript.trim();
    if (!clean) return;
    setMessage(clean);
    setLoading(true);
    setError(null);
    try {
      const response = await askVoiceTranscript(clean);
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to process voice.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="grid min-h-[calc(100vh-116px)] gap-4 lg:grid-cols-[390px_minmax(0,1fr)_320px]">
      <aside className="glass flex flex-col rounded-lg">
        <div className="border-b border-line px-5 py-5">
          <p className="flex items-center gap-2 text-xs font-bold uppercase tracking-[0.22em] text-radar">
            <Sparkles size={15} />
            Ask Hermes
          </p>
          <h2 className="mt-2 text-2xl font-black text-white">Rental second opinion</h2>
          <p className="mt-2 text-sm leading-6 text-slate-400">
            Not a marketplace. Just a focused Bengaluru rent check before you pay.
          </p>
        </div>

        <div className="flex flex-1 flex-col gap-5 px-5 py-5">
          <div>
            <label htmlFor="question" className="mb-2 block text-xs font-bold uppercase tracking-[0.18em] text-slate-500">
              Question
            </label>
            <textarea
              id="question"
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              rows={7}
              className="min-h-[188px] w-full resize-none rounded-lg border border-line bg-ink/70 p-4 text-base leading-7 text-white outline-none transition placeholder:text-slate-600 focus:border-radar/60 focus:ring-4 focus:ring-radar/10"
              placeholder="Ask about rent fairness, deposit, scam risk, or negotiation..."
            />
            <button
              type="button"
              disabled={loading || !message.trim()}
              onClick={() => submitText()}
              className="mt-3 flex w-full items-center justify-center gap-2 rounded-lg bg-radar px-5 py-4 text-base font-black text-ink transition hover:bg-radar/90 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Send size={18} />
              Ask Hermes
            </button>
          </div>

          <VoiceRecorder
            disabled={loading}
            onTranscript={submitVoice}
            onPartialTranscript={setMessage}
          />

          <div className="flex-1">
            <p className="mb-3 flex items-center gap-2 text-xs font-bold uppercase tracking-[0.18em] text-slate-500">
              <Search size={14} />
              Example checks
            </p>
            <div className="grid gap-2">
              {examples.map((example) => (
                <button
                  key={example}
                  type="button"
                  onClick={() => {
                    setMessage(example);
                    void submitText(example);
                  }}
                  className="control rounded-lg px-4 py-3 text-left text-sm leading-6 text-slate-300 transition hover:border-radar/40 hover:bg-radar/10 hover:text-white"
                >
                  {example}
                </button>
              ))}
            </div>
          </div>

          {error ? (
            <div className="rounded-lg border border-danger/40 bg-danger/10 p-4 text-sm leading-6 text-danger">
              {error}
            </div>
          ) : null}
        </div>
      </aside>

      <main className="min-w-0">
        {loading ? (
          <LoadingState />
        ) : result ? (
          <ResultCard result={result} />
        ) : (
          <EmptyWorkspace />
        )}
      </main>

      <MarketRail result={result} />
    </section>
  );
}

function EmptyWorkspace() {
  return (
    <div className="glass flex min-h-full items-center justify-center rounded-lg p-8 text-center">
      <div className="max-w-lg">
        <div className="mx-auto grid h-20 w-20 place-items-center rounded-lg border border-radar/30 bg-radar/10 text-radar">
          <Gauge size={34} />
        </div>
        <p className="mt-6 text-3xl font-black text-white">Ready to inspect a rent quote.</p>
        <p className="mt-3 text-base leading-7 text-slate-400">
          Ask about a Bengaluru area, rent, deposit, listing text, or negotiation angle.
          Hermes will return a score, fair band, risk read, and action script.
        </p>
      </div>
    </div>
  );
}

function MarketRail({ result }: { result: RentRadarResponse | null }) {
  const rent = result?.rent ? `₹${result.rent.toLocaleString("en-IN")}` : "Waiting";
  const area = result?.area || "No area";
  const risk = result?.risk_level || "Pending";
  const score = result ? `${result.truth_score}/100` : "Pending";

  return (
    <aside className="glass rounded-lg px-5 py-5">
      <p className="text-xs font-bold uppercase tracking-[0.22em] text-radar">
        Market context
      </p>
      <div className="mt-5 space-y-3">
        <RailStat icon={<MapPinned size={18} />} label="Area" value={area} accent="text-radar" />
        <RailStat icon={<Banknote size={18} />} label="Quoted Rent" value={rent} accent="text-warning" />
        <RailStat icon={<Gauge size={18} />} label="Truth Score" value={score} accent="text-mint" />
        <RailStat icon={<ShieldAlert size={18} />} label="Risk Level" value={risk} accent="text-danger" />
      </div>

      <div className="mt-6 border-t border-line pt-5">
        <p className="text-sm font-bold text-white">What this checks</p>
        <div className="mt-3 space-y-3 text-sm leading-6 text-slate-400">
          <p>Price against area benchmarks and nearby sample listings.</p>
          <p>Deposit pressure, missing details, urgency language, and suspicious payment requests.</p>
          <p>Negotiation language renters can send without sounding unsure.</p>
        </div>
      </div>

      <div className="mt-6 rounded-lg border border-radar/25 bg-radar/10 p-4">
        <p className="text-xs font-bold uppercase tracking-[0.18em] text-radar">
          Hermes by Nous Research
        </p>
        <p className="mt-2 text-sm leading-6 text-slate-300">
          RentRadar uses that identity as the renter-facing intelligence layer.
        </p>
      </div>
    </aside>
  );
}

function RailStat({
  icon,
  label,
  value,
  accent
}: {
  icon: ReactNode;
  label: string;
  value: string;
  accent: string;
}) {
  return (
    <div className="panel flex items-center gap-3 rounded-lg px-4 py-3">
      <span className={accent}>{icon}</span>
      <span className="min-w-0">
        <span className="block text-[10px] uppercase tracking-[0.18em] text-slate-500">
          {label}
        </span>
        <span className="block truncate text-sm font-bold text-white">{value}</span>
      </span>
    </div>
  );
}
