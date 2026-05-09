"use client";

import { useRef, useState } from "react";
import { Mic, Square } from "lucide-react";

type VoiceRecorderProps = {
  disabled?: boolean;
  onTranscript: (transcript: string) => Promise<void>;
  onPartialTranscript?: (transcript: string) => void;
};

type SpeechRecognitionLike = {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  onresult: ((event: SpeechRecognitionEventLike) => void) | null;
  onerror: (() => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
};

type SpeechRecognitionEventLike = {
  results: {
    length: number;
    [index: number]: {
      isFinal: boolean;
      [index: number]: { transcript: string };
    };
  };
};

type SpeechRecognitionConstructor = new () => SpeechRecognitionLike;

type SpeechWindow = Window &
  typeof globalThis & {
    SpeechRecognition?: SpeechRecognitionConstructor;
    webkitSpeechRecognition?: SpeechRecognitionConstructor;
  };

export default function VoiceRecorder({
  disabled,
  onTranscript,
  onPartialTranscript
}: VoiceRecorderProps) {
  const [listening, setListening] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [liveTranscript, setLiveTranscript] = useState("");
  const recognitionRef = useRef<SpeechRecognitionLike | null>(null);
  const finalTranscriptRef = useRef("");
  const latestTranscriptRef = useRef("");

  async function start() {
    setError(null);
    setLiveTranscript("");
    finalTranscriptRef.current = "";
    latestTranscriptRef.current = "";

    const speechWindow = window as SpeechWindow;
    const Recognition =
      speechWindow.SpeechRecognition || speechWindow.webkitSpeechRecognition;

    if (!Recognition) {
      setError("Browser speech recognition is not available here. Type your question instead.");
      return;
    }

    try {
      const recognition = new Recognition();
      recognition.continuous = false;
      recognition.interimResults = true;
      recognition.lang = "en-IN";
      recognition.onresult = (event) => {
        let interim = "";
        for (let index = 0; index < event.results.length; index += 1) {
          const result = event.results[index];
          const text = result[0]?.transcript || "";
          if (result.isFinal) {
            finalTranscriptRef.current += ` ${text}`;
          } else {
            interim += ` ${text}`;
          }
        }
        const display = `${finalTranscriptRef.current} ${interim}`.trim();
        latestTranscriptRef.current = display;
        setLiveTranscript(display);
        onPartialTranscript?.(display);
      };
      recognition.onerror = () => {
        setError("Voice recognition failed. Please try again or type the question.");
        setListening(false);
      };
      recognition.onend = async () => {
        setListening(false);
        const transcript =
          finalTranscriptRef.current.trim() || latestTranscriptRef.current.trim();
        if (transcript) {
          await onTranscript(transcript);
        }
      };
      recognitionRef.current = recognition;
      recognition.start();
      setListening(true);
    } catch {
      setError("Microphone access was blocked or unavailable.");
    }
  }

  function stop() {
    recognitionRef.current?.stop();
    recognitionRef.current = null;
    setListening(false);
  }

  return (
    <div className="panel rounded-lg p-4">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="font-semibold text-white">Voice question</p>
          <p className="text-sm text-slate-400">
            Browser speech-to-text. No cloud transcription required.
          </p>
        </div>
        <button
          type="button"
          disabled={disabled}
          onClick={listening ? stop : start}
          className={`flex items-center justify-center gap-2 rounded-md px-4 py-3 text-sm font-bold transition ${
            listening
              ? "bg-danger text-white hover:bg-danger/90"
              : "bg-mint text-ink hover:bg-mint/90"
          } disabled:cursor-not-allowed disabled:opacity-50`}
        >
          {listening ? <Square size={16} /> : <Mic size={16} />}
          {listening ? "Stop" : "Speak"}
        </button>
      </div>
      {liveTranscript ? (
        <p className="mt-3 rounded-md border border-line bg-ink/50 px-3 py-2 text-sm text-slate-200">
          {liveTranscript}
        </p>
      ) : null}
      {error ? <p className="mt-3 text-sm text-danger">{error}</p> : null}
    </div>
  );
}
