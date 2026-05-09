import { DatabaseZap, Gauge, ShieldCheck } from "lucide-react";

const checks = [
  { icon: <DatabaseZap size={17} />, text: "Searching Elastic rental intelligence" },
  { icon: <Gauge size={17} />, text: "Calculating fair-rent band and score" },
  { icon: <ShieldCheck size={17} />, text: "Checking scam and deposit signals" }
];

export default function LoadingState() {
  return (
    <div className="glass flex min-h-full items-center justify-center rounded-lg p-8">
      <div className="w-full max-w-md">
        <div className="mx-auto grid h-20 w-20 place-items-center rounded-lg border border-radar/35 bg-radar/10 text-radar">
          <div className="h-10 w-10 animate-pulse rounded-full border-2 border-radar/80 border-t-transparent" />
        </div>
        <p className="mt-6 text-center text-2xl font-black text-white">
          Hermes is checking Bengaluru rental data
        </p>
        <div className="mt-6 space-y-3">
          {checks.map((check) => (
            <div key={check.text} className="panel flex items-center gap-3 rounded-lg px-4 py-3 text-sm text-slate-300">
              <span className="text-mint">{check.icon}</span>
              {check.text}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
