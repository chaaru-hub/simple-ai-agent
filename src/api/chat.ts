import type { ChatResponse, ApiError, ChatMessage } from "../types/chat";

const API_BASE = "/api";

export async function sendMessage(
  message: string,
  messages: ChatMessage[] = [],
  image?: string,
  model?: string,
): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, messages, image, model }),
  });

  if (!response.ok) {
    let errorData: ApiError | null = null;
    try {
      errorData = (await response.json()) as ApiError;
    } catch {
      // ignore parse errors
    }
    throw new Error(
      errorData?.error ?? `Server error (${response.status})`,
    );
  }

  return (await response.json()) as ChatResponse;
}

export async function healthCheck(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE}/health`);
    return response.ok;
  } catch {
    return false;
  }
}