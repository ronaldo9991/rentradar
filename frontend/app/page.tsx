import ChatPanel from "@/components/ChatPanel";
import type { ReactNode } from "react";
import { Database, MapPin, Radar, ShieldCheck, Volume2 } from "lucide-react";

const examples = [
  "Is 45k for 2BHK in HSR fair?",
  "Is this Bellandur flat asking too much deposit?",
  "Check scam risk: owner abroad, token now, no visit.",
  "Give me a negotiation script for 2BHK in Indiranagar at 58k."
];

export default function Home() {
  return (
    <main className="min-h-screen overflow-hidden px-4 py-4 text-slate-100 sm:px-6 lg:px-8">
      <section className="mx-auto flex w-full max-w-[1480px] flex-col gap-4">
        <header className="glass flex flex-col gap-4 rounded-lg px-4 py-4 sm:px-5 lg:flex-row lg:items-center lg:justify-between">
          <div className="flex min-w-0 items-center gap-4">
            <div className="grid h-12 w-12 shrink-0 place-items-center rounded-lg border border-radar/35 bg-radar/10 text-radar">
              <Radar size={24} strokeWidth={2.2} />
            </div>
            <div className="min-w-0">
              <p className="text-[11px] font-bold uppercase tracking-[0.24em] text-radar">
                Bengaluru rental intelligence
              </p>
              <h1 className="truncate text-2xl font-black tracking-tight text-white sm:text-3xl">
                RentRadar AI by Hermes
              </h1>
            </div>
          </div>

          <div className="grid gap-2 text-xs text-slate-300 sm:grid-cols-4 lg:min-w-[680px]">
            <StatusChip icon={<ShieldCheck size={15} />} label="Truth Score" value="Deterministic" />
            <StatusChip icon={<Database size={15} />} label="Data Layer" value="Elastic Cloud" />
            <StatusChip icon={<Volume2 size={15} />} label="Voice" value="Browser Native" />
            <StatusChip icon={<MapPin size={15} />} label="Coverage" value="Bengaluru only" />
          </div>
        </header>

        <ChatPanel examples={examples} />
      </section>
    </main>
  );
}

function StatusChip({
  icon,
  label,
  value
}: {
  icon: ReactNode;
  label: string;
  value: string;
}) {
  return (
    <div className="control flex items-center gap-3 rounded-lg px-3 py-2">
      <span className="text-mint">{icon}</span>
      <span className="min-w-0">
        <span className="block text-[10px] uppercase tracking-[0.18em] text-slate-500">
          {label}
        </span>
        <span className="block truncate font-bold text-slate-100">{value}</span>
      </span>
    </div>
  );
}
