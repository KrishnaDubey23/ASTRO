import axios from "axios";
import type { ChatReply, GeneratePayload, Kundli, LocationMatch } from "../types/kundli";

function apiBaseUrl(): string {
  const configured = (import.meta.env.VITE_API_URL || "").trim();
  if (!configured) return "/api";
  const trimmed = configured.replace(/\/$/, "");
  return trimmed.endsWith("/api") ? trimmed : `${trimmed}/api`;
}

const client = axios.create({
  baseURL: apiBaseUrl(),
});

export async function searchLocations(query: string, country: string): Promise<LocationMatch[]> {
  const response = await client.get<{ matches: LocationMatch[] }>("/locations/search", {
    params: { q: query, country },
  });
  return response.data.matches;
}

export async function generateKundli(payload: GeneratePayload): Promise<Kundli> {
  const response = await client.post<Kundli>("/kundli/generate", payload);
  return response.data;
}

export async function fetchKundli(chartId: string, language?: "en" | "hi"): Promise<Kundli> {
  const response = await client.get<Kundli>(`/kundli/${chartId}`, {
    params: language ? { language } : undefined,
  });
  return response.data;
}

export async function askChart(chartId: string, question: string, language: "en" | "hi"): Promise<ChatReply> {
  const response = await client.post<ChatReply>(`/kundli/${chartId}/ask`, { question, language });
  return response.data;
}

export function errorMessage(error: unknown): string {
  if (!axios.isAxiosError(error)) {
    return "The request failed.";
  }
  if (!error.response) {
    return "The calculation service is not running.";
  }
  const detail = error.response.data?.detail;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail
      .map((item) => (typeof item?.msg === "string" ? item.msg : "Check the birth details."))
      .join(" ");
  }
  return "The calculation service rejected the request.";
}
