import { useRef, useEffect } from "react";
import { Sparkles } from "lucide-react";

import MessageBubble from "./MessageBubble";
import TypingIndicator from "./TypingIndicator";
import type { Conversation } from "../types/chat";

interface ChatAreaProps {
  conversation: Conversation | undefined;
  isLoading: boolean;
  streamingMessage?: string | null;
  isStreaming?: boolean;
}

export default function ChatArea({ conversation, isLoading, streamingMessage, isStreaming }: ChatAreaProps) {
  const bottomRef = useRef<HTMLDivElement>(null);
  const messages = conversation?.messages ?? [];

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  // Empty state
  if (messages.length === 0) {
    return (
      <div className="flex h-full flex-1 flex-col items-center justify-center px-6 py-16">
        {/* Logo */}
        <div className="mb-8 flex h-14 w-14 items-center justify-center rounded-2xl bg-primary/10 ring-1 ring-primary/20">
          <Sparkles className="h-7 w-7 text-primary" />
        </div>

        <h1 className="mb-2 text-center font-heading text-2xl font-semibold text-foreground">
          What can I help with?
        </h1>
        <p className="mb-10 max-w-md text-center text-sm text-muted-foreground">
          Ask me anything — I can answer questions, write code, solve math, explain concepts, and more.
        </p>

      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto h-full">
      <div className="mx-auto flex max-w-3xl flex-col gap-5 px-4 py-8 sm:px-6">
        {messages.map((msg, i) => (
          <div
            key={msg.id}
            className="message-stagger"
            style={{ animationDelay: `${i * 0.04}s` }}
          >
            <MessageBubble message={msg} />
          </div>
        ))}

        {isStreaming && streamingMessage ? (
          <div className="flex items-start gap-3 px-1">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary/10 ring-1 ring-primary/20">
              <Sparkles className="h-4 w-4 text-primary" />
            </div>
            <div className="flex-1 overflow-hidden">
              <MessageBubble
                message={{
                  id: "streaming",
                  role: "assistant",
                  content: streamingMessage,
                  timestamp: Date.now(),
                }}
              />
              <span className="inline-block h-4 w-1.5 ml-0.5 bg-primary/70 animate-pulse rounded-sm" />
            </div>
          </div>
        ) : isLoading && (
          <div className="typing-fade-in flex items-start gap-3 px-1">
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-accent/10 ring-1 ring-accent/20">
              <Sparkles className="h-4 w-4 text-accent" />
            </div>
            <TypingIndicator />
          </div>
        )}

        <div ref={bottomRef} />
      </div>
    </div>
  );
}

