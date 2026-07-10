/**
 * useChat.ts — React hook managing conversation state with backend persistence.
 *
 * Conversations and messages are stored in SQLite via the FastAPI backend.
 * The hook loads conversation summaries on mount, fetches full message
 * lists when a conversation is selected, and persists every message
 * through the API automatically.
 */

import { useState, useCallback, useEffect, useRef } from "react";
import type { Message, Conversation } from "../types/chat";
import {
  sendMessage as apiSendMessage,
  fetchConversations,
  fetchConversation,
  deleteConversation as apiDeleteConversation,
  deleteAllConversations,
} from "../api/chat";

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function generateId(): string {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 9);
}

function getConversationTitle(messages: Message[]): string {
  if (messages.length === 0) return "New conversation";

  const firstAssistant = messages.find((m) => m.role === "assistant");
  const firstUser = messages.find((m) => m.role === "user");

  // If the first user message has an image and little to no text
  if (
    firstUser?.image &&
    (!firstUser.content || firstUser.content === "[Image attached]")
  ) {
    const name = firstUser.fileName;
    if (name) return name;
    return "Image analysis";
  }

  // If there's an assistant response, use it — it's usually more descriptive
  if (firstAssistant) {
    const text = firstAssistant.content
      .replace(/[#*`_~\[\]]/g, "")
      .replace(/\s+/g, " ")
      .trim();
    return text.slice(0, 60) + (text.length > 60 ? "…" : "");
  }

  // Fall back to the first user message
  if (firstUser) {
    const text =
      firstUser.content || (firstUser.image ? "📷 Image" : "");
    return text.slice(0, 60) + (text.length > 60 ? "…" : "");
  }

  return "New conversation";
}

// ---------------------------------------------------------------------------
// Hook
// ---------------------------------------------------------------------------

export function useChat() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversation, setActiveConversation] =
    useState<Conversation | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isInitialLoading, setIsInitialLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Keep track of which conversation is "active" by its string ID.
  // null means "new conversation" (nothing saved on the backend yet).
  const [activeId, setActiveId] = useState<string | null>(null);
  const [backendId, setBackendId] = useState<number | null>(null);

  const isMounted = useRef(true);

  // -----------------------------------------------------------------------
  // On mount: load all conversation summaries from the backend
  // -----------------------------------------------------------------------
  useEffect(() => {
    isMounted.current = true;

    fetchConversations()
      .then((list) => {
        if (!isMounted.current) return;
        setConversations(list);
        // If there are conversations, select the most recent one
        if (list.length > 0) {
          const first = list[0];
          setActiveId(first.id);
          setBackendId(Number(first.id));
          // Load its full messages
          return fetchConversation(Number(first.id));
        }
        return null;
      })
      .then((full) => {
        if (!isMounted.current) return;
        if (full) {
          setActiveConversation(full);
        }
      })
      .catch((err) => {
        if (!isMounted.current) return;
        console.warn("Failed to load conversations:", err);
        setError("Could not load conversations. Is the backend running?");
      })
      .finally(() => {
        if (isMounted.current) setIsInitialLoading(false);
      });

    return () => {
      isMounted.current = false;
    };
  }, []);

  // -----------------------------------------------------------------------
  // Refresh the conversation summary list from the backend
  // -----------------------------------------------------------------------
  const refreshConversations = useCallback(async () => {
    try {
      const list = await fetchConversations();
      if (isMounted.current) setConversations(list);
    } catch {
      // silent — individual operations handle errors
    }
  }, []);

  // -----------------------------------------------------------------------
  // Send a message
  // -----------------------------------------------------------------------
  const send = useCallback(
    async (content: string, image?: string, model?: string) => {
      if ((!content.trim() && !image) || isLoading) return;

      setError(null);

      // --- Optimistic: add user message to active conversation ---
      const userMsg: Message = {
        id: generateId(),
        role: "user",
        content,
        image,
        timestamp: Date.now(),
      };

      setActiveConversation((prev) => {
        if (!prev) {
          // New conversation — create a local placeholder
          return {
            id: generateId(),
            title: content.slice(0, 60) + (content.length > 60 ? "…" : ""),
            messages: [userMsg],
            createdAt: Date.now(),
            updatedAt: Date.now(),
          };
        }
        return {
          ...prev,
          messages: [...prev.messages, userMsg],
          updatedAt: Date.now(),
          title: getConversationTitle([...prev.messages, userMsg]),
        };
      });

      setIsLoading(true);

      try {
        // --- Call the backend ---
        const history =
          activeConversation?.messages.map((m) => ({
            role: m.role,
            content: m.content,
          })) ?? [];

        const { response, conversation_id } = await apiSendMessage(
          content,
          history,
          image,
          model,
          backendId,
        );

        const assistantMsg: Message = {
          id: generateId(),
          role: "assistant",
          content: response,
          timestamp: Date.now(),
        };

        // --- Update local state with AI response ---
        setActiveConversation((prev) => {
          if (!prev) return null;
          return {
            ...prev,
            id: String(conversation_id),
            messages: [...prev.messages, assistantMsg],
            updatedAt: Date.now(),
            title: getConversationTitle([...prev.messages, assistantMsg]),
          };
        });

        // Track the backend ID for future messages
        setBackendId(conversation_id);
        setActiveId(String(conversation_id));

        // Refresh the sidebar summary list
        await refreshConversations();
      } catch (err) {
        const message =
          err instanceof Error ? err.message : "Something went wrong";
        setError(message);

        const errorMsg: Message = {
          id: generateId(),
          role: "assistant",
          content: `⚠️ **Error:** ${message}\n\nMake sure the backend server is running.`,
          timestamp: Date.now(),
        };

        setActiveConversation((prev) => {
          if (!prev) return null;
          return {
            ...prev,
            messages: [...prev.messages, errorMsg],
            updatedAt: Date.now(),
          };
        });
      } finally {
        setIsLoading(false);
      }
    },
    [activeConversation, isLoading, backendId, refreshConversations],
  );

  // -----------------------------------------------------------------------
  // New conversation (creates nothing until the first message is sent)
  // -----------------------------------------------------------------------
  const newConversation = useCallback(() => {
    setActiveId(null);
    setBackendId(null);
    setActiveConversation(null);
    setError(null);
  }, []);

  // -----------------------------------------------------------------------
  // Select a conversation from the sidebar — load its full messages
  // -----------------------------------------------------------------------
  const selectConversation = useCallback(
    async (id: string) => {
      setActiveId(id);
      setBackendId(Number(id));
      setError(null);
      setIsLoading(true);

      try {
        const conv = await fetchConversation(Number(id));
        if (isMounted.current) {
          setActiveConversation(conv);
        }
      } catch (err) {
        const msg =
          err instanceof Error ? err.message : "Failed to load conversation";
        setError(msg);
      } finally {
        if (isMounted.current) setIsLoading(false);
      }
    },
    [],
  );

  // -----------------------------------------------------------------------
  // Delete a single conversation (backend + local state)
  // -----------------------------------------------------------------------
  const deleteConversationBackend = useCallback(
    async (id: string) => {
      try {
        await apiDeleteConversation(Number(id));
      } catch (err) {
        const msg =
          err instanceof Error
            ? err.message
            : "Failed to delete conversation";
        setError(msg);
        return;
      }

      setConversations((prev) => {
        const next = prev.filter((c) => c.id !== id);
        return next;
      });

      // If the deleted conversation was active, clear selection
      if (id === activeId) {
        setActiveId(null);
        setBackendId(null);
        setActiveConversation(null);
      }

      // Refresh the list to get accurate counts
      await refreshConversations();
    },
    [activeId, refreshConversations],
  );

  // -----------------------------------------------------------------------
  // Clear all conversations (backend + local state)
  // -----------------------------------------------------------------------
  const clearConversationsBackend = useCallback(async () => {
    try {
      await deleteAllConversations();
    } catch (err) {
      const msg =
        err instanceof Error
          ? err.message
          : "Failed to clear conversations";
      setError(msg);
      return;
    }

    setConversations([]);
    setActiveId(null);
    setBackendId(null);
    setActiveConversation(null);

    await refreshConversations();
  }, [refreshConversations]);

  // -----------------------------------------------------------------------
  // Return the active conversation's messages (empty array if none)
  // -----------------------------------------------------------------------
  const activeMessages: Message[] = activeConversation?.messages ?? [];

  return {
    conversations,
    activeConversation: activeConversation ?? {
      id: "",
      title: "",
      messages: [],
      createdAt: Date.now(),
      updatedAt: Date.now(),
    },
    activeId,
    isLoading: isLoading || isInitialLoading,
    error,
    send,
    newConversation,
    selectConversation,
    deleteConversation: deleteConversationBackend,
    clearConversations: clearConversationsBackend,
  };
}