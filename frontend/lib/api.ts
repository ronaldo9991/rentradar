import type { RentRadarResponse } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

async function parseResponse(response: Response): Promise<RentRadarResponse> {
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || "RentRadar request failed");
  }
  return response.json();
}

export async function askText(message: string): Promise<RentRadarResponse> {
  const response = await fetch(`${API_BASE}/ask-text`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message })
  });
  return parseResponse(response);
}

export async function askVoiceTranscript(
  transcript: string
): Promise<RentRadarResponse> {
  const body = new FormData();
  body.append("transcript", transcript);

  const response = await fetch(`${API_BASE}/ask-voice`, {
    method: "POST",
    body
  });
  return parseResponse(response);
}
