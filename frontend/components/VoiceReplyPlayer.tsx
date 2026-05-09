"use client";

import { useEffect, useRef, useState } from "react";
import { Square, Volume2 } from "lucide-react";

type VoiceReplyPlayerProps = {
  audioUrl: string | null;
  text: string;
};

export default function VoiceReplyPlayer({ audioUrl, text }: VoiceReplyPlayerProps) {
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [speaking, setSpeaking] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(false);

  useEffect(() => {
    setSpeechSupported(typeof window !== "undefined" && "speechSynthesis" in window);
    return () => {
      if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  function pickVoice() {
    const voices = window.speechSynthesis.getVoices();
    return (
      voices.find((voice) => voice.lang.toLowerCase() === "en-in") ||
      voices.find((voice) => voice.lang.toLowerCase().startsWith("en-")) ||
      voices[0]
    );
  }

  async function play() {
    if (audioUrl && audioRef.current) {
      await audioRef.current.play();
      return;
    }

    if (!speechSupported || !text.trim()) return;

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    const voice = pickVoice();
    if (voice) utterance.voice = voice;
    utterance.lang = voice?.lang || "en-IN";
    utterance.rate = 0.96;
    utterance.pitch = 1;
    utterance.onstart = () => setSpeaking(true);
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);
    window.speechSynthesis.speak(utterance);
  }

  function stop() {
    if (audioRef.current) {
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
    }
    if (speechSupported) {
      window.speechSynthesis.cancel();
    }
    setSpeaking(false);
  }

  return (
    <div className="rounded-lg border border-mint/25 bg-mint/10 p-4">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-sm font-semibold text-mint">Voice reply</p>
          <p className="mt-1 text-sm text-slate-300">
            {audioUrl
              ? "Playing generated voice audio."
              : "Browser voice reply is active. No AWS required."}
          </p>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            onClick={play}
            disabled={!audioUrl && !speechSupported}
            className="flex items-center gap-2 rounded-md bg-mint px-4 py-2 text-sm font-black text-ink transition hover:bg-mint/90 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Volume2 size={16} />
            {speaking ? "Speaking" : "Play Voice Reply"}
          </button>
          <button
            type="button"
            onClick={stop}
            className="flex items-center gap-2 rounded-md border border-line bg-white/[0.04] px-4 py-2 text-sm font-bold text-slate-200 transition hover:border-danger/50 hover:text-white"
          >
            <Square size={15} />
            Stop
          </button>
        </div>
      </div>

      {audioUrl ? (
        <audio ref={audioRef} className="mt-3 w-full" controls src={audioUrl}>
          Your browser does not support audio playback.
        </audio>
      ) : null}
    </div>
  );
}
