/**
 * chat.ts — API functions for communicating with the Python backend.
 *
 * All requests go through the Vite proxy (/api → localhost:8001) in dev
 * and are served by the same domain in production.
 */

import type {
  ChatResponse,
  ApiError,
  ChatMessage,
  Conversation,
  Message,
} from "../types/chat";

export const API_BASE = "/api";

// ---------------------------------------------------------------------------
// Generic fetch wrapper
// ---------------------------------------------------------------------------

export async function apiFetch<T>(
  url: string,
  options?: RequestInit,
): Promise<T> {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });

  if (!response.ok) {
    let errorData: ApiError | null = null;
    try {
      errorData = (await response.json()) as ApiError;
    } catch {
      // ignore parse errors
    }
    const detail = errorData?.detail as unknown;
    const detailText = Array.isArray(detail)
      ? (detail[0] as { msg?: string } | undefined)?.msg
      : typeof detail === "string"
        ? detail
        : undefined;
    throw new Error(
      errorData?.error ?? detailText ?? `Server error (${response.status})`,
    );
  }

  return (await response.json()) as T;
}

// ---------------------------------------------------------------------------
// Chat
// ---------------------------------------------------------------------------

export async function sendMessage(
  message: string,
  messages: ChatMessage[] = [],
  image?: string,
  model?: string,
  conversationId?: number | null,
): Promise<ChatResponse> {
  return apiFetch<ChatResponse>(`${API_BASE}/chat`, {
    method: "POST",
    body: JSON.stringify({
      message,
      messages,
      image,
      model,
      conversation_id: conversationId ?? null,
    }),
  });
}

// ---------------------------------------------------------------------------
// Conversations
// ---------------------------------------------------------------------------

/** Fetch all conversations (summaries only, no messages). */
export async function fetchConversations(): Promise<Conversation[]> {
  const data = await apiFetch<BackendConversation[]>(`${API_BASE}/conversations`);
  return data.map(toFrontendConversation);
}

/** Fetch a single conversation with all its messages. */
export async function fetchConversation(id: number): Promise<Conversation> {
  const data = await apiFetch<BackendConversationDetail>(
    `${API_BASE}/conversations/${id}`,
  );
  return toFrontendConversationDetail(data);
}

/** Delete a conversation and all its messages. */
export async function deleteConversation(id: number): Promise<boolean> {
  const data = await apiFetch<{ success: boolean }>(
    `${API_BASE}/conversations/${id}`,
    { method: "DELETE" },
  );
  return data.success;
}

/** Delete all conversations for the current user. */
export async function deleteAllConversations(): Promise<boolean> {
  const data = await apiFetch<{ success: boolean }>(
    `${API_BASE}/conversations`,
    { method: "DELETE" },
  );
  return data.success;
}

// ---------------------------------------------------------------------------
// Health
// ---------------------------------------------------------------------------

export async function healthCheck(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE}/health`);
    return response.ok;
  } catch {
    return false;
  }
}

// ---------------------------------------------------------------------------
// Settings
// ---------------------------------------------------------------------------

export interface SettingsInfo {
  groq_key_configured: boolean;
  groq_key_masked: string;
  anthropic_key_configured: boolean;
  anthropic_key_masked: string;
}

export async function fetchSettings(): Promise<SettingsInfo> {
  return apiFetch<SettingsInfo>(`${API_BASE}/settings`);
}

export async function saveSettings(
  groqApiKey?: string,
  anthropicApiKey?: string,
): Promise<SettingsInfo> {
  return apiFetch<SettingsInfo>(`${API_BASE}/settings`, {
    method: "POST",
    body: JSON.stringify({
      groq_api_key: groqApiKey,
      anthropic_api_key: anthropicApiKey,
    }),
  });
}


// ---------------------------------------------------------------------------
// Type conversion helpers (backend ↔ frontend)
// ---------------------------------------------------------------------------

interface BackendConversation {
  id: number;
  title: string;
  message_count: number;
  created_at: number;
  updated_at: number;
}

interface BackendMessage {
  id: number;
  role: string;
  content: string;
  image?: string | null;
  file_name?: string | null;
  timestamp: number;
}

interface BackendConversationDetail {
  id: number;
  title: string;
  messages: BackendMessage[];
  created_at: number;
  updated_at: number;
}

function toFrontendConversation(bc: BackendConversation): Conversation {
  return {
    id: String(bc.id),
    title: bc.title,
    // Populate with placeholder Messages so that conv.messages.length
    // returns the correct count for the sidebar display — the Sidebar
    // component uses messages.length to show "N messages".
    messages: new Array(bc.message_count) as Message[],
    createdAt: bc.created_at,
    updatedAt: bc.updated_at,
  };
}

function toFrontendConversationDetail(bc: BackendConversationDetail): Conversation {
  return {
    id: String(bc.id),
    title: bc.title,
    messages: bc.messages.map(toFrontendMessage),
    createdAt: bc.created_at,
    updatedAt: bc.updated_at,
  };
}

function toFrontendMessage(bm: BackendMessage): Message {
  return {
    id: `msg-${bm.id}`,
    role: bm.role as "user" | "assistant",
    content: bm.content,
    image: bm.image ?? undefined,
    fileName: bm.file_name ?? undefined,
    timestamp: bm.timestamp,
  };
}