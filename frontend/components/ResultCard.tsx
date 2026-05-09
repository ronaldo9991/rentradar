import {
  AlertTriangle,
  BadgeCheck,
  Banknote,
  ClipboardList,
  Home,
  MessageSquareQuote,
  ShieldAlert
} from "lucide-react";
import type { ReactNode } from "react";
import type { RentRadarResponse } from "@/lib/types";
import VoiceReplyPlayer from "./VoiceReplyPlayer";

function riskClasses(risk: string) {
  if (risk === "High") return "border-danger/50 bg-danger/10 text-danger";
  if (risk === "Medium") return "border-warning/50 bg-warning/10 text-warning";
  return "border-mint/50 bg-mint/10 text-mint";
}

export default function ResultCard({ result }: { result: RentRadarResponse }) {
  return (
    <article className="glass min-h-full overflow-hidden rounded-lg">
      <header className="grid gap-5 border-b border-line px-5 py-5 xl:grid-cols-[minmax(0,1fr)_190px]">
        <div className="min-w-0">
          <p className="flex items-center gap-2 text-xs font-bold uppercase tracking-[0.22em] text-radar">
            <BadgeCheck size={15} />
            Hermes verdict
          </p>
          <h2 className="mt-2 text-3xl font-black text-white">
            {result.area || "Bengaluru rental check"}
          </h2>
          <p className="mt-2 text-sm capitalize text-slate-400">
            {result.intent.replaceAll("_", " ")}
          </p>
          <p className="mt-4 max-w-3xl text-base leading-7 text-slate-200">
            {result.text_response}
          </p>
        </div>
        <ScoreGauge score={result.truth_score} risk={result.risk_level} />
      </header>

      <section className="grid gap-3 border-b border-line px-5 py-4 md:grid-cols-3">
        <Metric icon={<ShieldAlert size={18} />} label="Risk Level" value={result.risk_level} badgeClass={riskClasses(result.risk_level)} />
        <Metric icon={<Banknote size={18} />} label="Fair Rent Range" value={result.fair_rent_range} />
        <Metric icon={<Home size={18} />} label="Detected Home" value={result.bhk ? `${result.bhk}BHK` : "BHK unknown"} />
      </section>

      {result.transcript ? (
        <section className="border-b border-line px-5 py-4">
          <p className="text-xs font-bold uppercase tracking-[0.18em] text-slate-500">
            Transcript
          </p>
          <p className="mt-2 text-sm leading-6 text-slate-200">{result.transcript}</p>
        </section>
      ) : null}

      <section className="grid gap-5 px-5 py-5 xl:grid-cols-[minmax(0,1fr)_minmax(280px,0.58fr)]">
        <div className="space-y-5">
          <Block title="Pricing Analysis" body={result.pricing_analysis} icon={<Banknote size={17} />} />
          <Block title="Area Insights" body={result.area_insights} icon={<Home size={17} />} />
          <Block title="Negotiation Script" body={result.negotiation_script} icon={<MessageSquareQuote size={17} />} strong />
          <VoiceReplyPlayer audioUrl={result.audio_url} text={result.text_response} />
        </div>

        <div className="space-y-5">
          <ListBlock title="Scam Signals" items={result.scam_signals} icon={<AlertTriangle size={17} />} />
          <ListBlock title="Questions to Ask" items={result.questions_to_ask} icon={<ClipboardList size={17} />} />
        </div>
      </section>
    </article>
  );
}

function ScoreGauge({ score, risk }: { score: number; risk: string }) {
  return (
    <div className="panel grid min-h-[178px] place-items-center rounded-lg p-4 text-center">
      <div
        className="grid h-32 w-32 place-items-center rounded-full"
        style={{
          background: `conic-gradient(#7cf7b2 ${score * 3.6}deg, rgba(148,163,184,0.16) 0deg)`
        }}
      >
        <div className="grid h-[104px] w-[104px] place-items-center rounded-full bg-ink">
          <div>
            <div className="text-4xl font-black text-mint">{score}</div>
            <div className="text-[10px] font-bold uppercase tracking-[0.18em] text-slate-500">
              Truth
            </div>
          </div>
        </div>
      </div>
      <span className={`mt-3 inline-flex rounded-full border px-3 py-1 text-xs font-bold ${riskClasses(risk)}`}>
        {risk} risk
      </span>
    </div>
  );
}

function Metric({
  icon,
  label,
  value,
  badgeClass
}: {
  icon: ReactNode;
  label: string;
  value: string;
  badgeClass?: string;
}) {
  return (
    <div className="panel flex items-center gap-3 rounded-lg px-4 py-3">
      <span className="text-radar">{icon}</span>
      <span className="min-w-0">
        <span className="block text-[10px] font-bold uppercase tracking-[0.18em] text-slate-500">
          {label}
        </span>
        {badgeClass ? (
          <span className={`mt-1 inline-flex rounded-full border px-2 py-0.5 text-sm font-bold ${badgeClass}`}>
            {value}
          </span>
        ) : (
          <span className="block truncate text-sm font-bold text-white">{value}</span>
        )}
      </span>
    </div>
  );
}

function Block({
  title,
  body,
  icon,
  strong = false
}: {
  title: string;
  body: string;
  icon: ReactNode;
  strong?: boolean;
}) {
  return (
    <div className="border-b border-line pb-5 last:border-b-0 last:pb-0">
      <h3 className="flex items-center gap-2 text-sm font-bold uppercase tracking-[0.18em] text-slate-500">
        <span className="text-radar">{icon}</span>
        {title}
      </h3>
      <p className={`mt-3 leading-7 ${strong ? "text-white" : "text-slate-200"}`}>
        {body}
      </p>
    </div>
  );
}

function ListBlock({
  title,
  items,
  icon
}: {
  title: string;
  items: string[];
  icon: ReactNode;
}) {
  return (
    <div>
      <h3 className="flex items-center gap-2 text-sm font-bold uppercase tracking-[0.18em] text-slate-500">
        <span className="text-warning">{icon}</span>
        {title}
      </h3>
      <ul className="mt-3 space-y-2">
        {items.map((item) => (
          <li key={item} className="panel rounded-lg px-4 py-3 text-sm leading-6 text-slate-200">
            {item}
          </li>
        ))}
      </ul>
    </div>
  );
}
