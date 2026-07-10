import { useState, useCallback } from "react";
import type { Message, Conversation } from "../types/chat";
import { sendMessage } from "../api/chat";

function generateId(): string {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 9);
}

function createNewConversation(): Conversation {
  return {
    id: generateId(),
    title: "New conversation",
    messages: [],
    createdAt: Date.now(),
    updatedAt: Date.now(),
  };
}

function getConversationTitle(messages: Message[]): string {
  if (messages.length === 0) return "New conversation";

  const firstAssistant = messages.find((m) => m.role === "assistant");
  const firstUser = messages.find((m) => m.role === "user");

  // If the first user message has an image and little to no text
  if (firstUser?.image && (!firstUser.content || firstUser.content === "[Image attached]")) {
    const name = firstUser.fileName;
    if (name) return `📷 ${name}`;
    return "📷 Image analysis";
  }

  // If there's an assistant response, use it — it's usually more descriptive
  if (firstAssistant) {
    const text = firstAssistant.content
      .replace(/[#*`_~\[\]]/g, "") // strip markdown syntax
      .replace(/\s+/g, " ")
      .trim();
    return text.slice(0, 60) + (text.length > 60 ? "…" : "");
  }

  // Fall back to the first user message
  if (firstUser) {
    const text = firstUser.content || (firstUser.image ? "📷 Image" : "");
    return text.slice(0, 60) + (text.length > 60 ? "…" : "");
  }

  return "New conversation";
}

const STORAGE_KEY = "ai-agent-conversations";

function loadConversations(): Conversation[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) return JSON.parse(raw) as Conversation[];
  } catch {
    // ignore
  }
  return [];
}

function saveConversations(conversations: Conversation[]) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(conversations));
  } catch {
    // ignore quota errors
  }
}

export function useChat() {
  const [conversations, setConversations] = useState<Conversation[]>(() => {
    const saved = loadConversations();
    return saved.length > 0 ? saved : [createNewConversation()];
  });
  const [activeId, setActiveId] = useState<string>(conversations[0]?.id ?? "");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const activeConversation = conversations.find((c) => c.id === activeId)
    ?? conversations[0];

  const updateConversation = useCallback(
    (convId: string, updater: (conv: Conversation) => Conversation) => {
      setConversations((prev) => {
        const next = prev.map((c) => (c.id === convId ? updater(c) : c));
        saveConversations(next);
        return next;
      });
    },
    [],
  );

  const send = useCallback(
    async (content: string, image?: string, model?: string) => {
      if ((!content.trim() && !image) || isLoading) return;

      setError(null);

      // Determine which conversation to use
      let targetId = activeId;
      let conv = conversations.find((c) => c.id === targetId);

      // If no active conversation or the active one already has messages, create new
      if (!conv) {
        const newConv = createNewConversation();
        newConv.title = content.slice(0, 60) + (content.length > 60 ? "…" : "");
        setConversations((prev) => {
          const next = [newConv, ...prev];
          saveConversations(next);
          return next;
        });
        setActiveId(newConv.id);
        targetId = newConv.id;
        conv = newConv;
      }

      const userMsg: Message = {
        id: generateId(),
        role: "user",
        content,
        image,
        timestamp: Date.now(),
      };

      updateConversation(targetId, (c) => ({
        ...c,
        messages: [...c.messages, userMsg],
        updatedAt: Date.now(),
        title: getConversationTitle([...c.messages, userMsg]),
      }));

      setIsLoading(true);

      try {
        // Build history: map messages to {role, content} for the API
        const conv = conversations.find((c) => c.id === targetId);
        const history = (conv?.messages ?? []).map((m) => ({
          role: m.role,
          content: m.content,
        }));

        const { response } = await sendMessage(content, history, image, model);

        const assistantMsg: Message = {
          id: generateId(),
          role: "assistant",
          content: response,
          timestamp: Date.now(),
        };

        updateConversation(targetId, (c) => ({
          ...c,
          messages: [...c.messages, assistantMsg],
          updatedAt: Date.now(),
          title: getConversationTitle([...c.messages, assistantMsg]),
        }));
      } catch (err) {
        const message =
          err instanceof Error ? err.message : "Something went wrong";
        setError(message);

        // Add error message as assistant message
        const errorMsg: Message = {
          id: generateId(),
          role: "assistant",
          content: `⚠️ **Error:** ${message}\n\nMake sure the backend server is running.`,
          timestamp: Date.now(),
        };

        updateConversation(targetId, (c) => ({
          ...c,
          messages: [...c.messages, errorMsg],
          updatedAt: Date.now(),
          title: getConversationTitle([...c.messages, errorMsg]),
        }));
      } finally {
        setIsLoading(false);
      }
    },
    [activeId, conversations, isLoading, updateConversation],
  );

  const newConversation = useCallback(() => {
    const conv = createNewConversation();
    setConversations((prev) => {
      const next = [conv, ...prev];
      saveConversations(next);
      return next;
    });
    setActiveId(conv.id);
    setError(null);
  }, []);

  const selectConversation = useCallback((id: string) => {
    setActiveId(id);
    setError(null);
  }, []);

  const deleteConversation = useCallback(
    (id: string) => {
      setConversations((prev) => {
        const next = prev.filter((c) => c.id !== id);
        saveConversations(next);
        if (next.length === 0) {
          const fresh = createNewConversation();
          setActiveId(fresh.id);
          return [fresh];
        }
        if (id === activeId) {
          setActiveId(next[0].id);
        }
        return next;
      });
    },
    [activeId],
  );

  const clearConversations = useCallback(() => {
    const fresh = createNewConversation();
    setConversations([fresh]);
    setActiveId(fresh.id);
    setError(null);
    saveConversations([]);
  }, []);

  return {
    conversations,
    activeConversation,
    activeId,
    isLoading,
    error,
    send,
    newConversation,
    selectConversation,
    deleteConversation,
    clearConversations,
  };
}