import { useRef, useEffect } from "react";
import { Sparkles } from "lucide-react";
import MessageBubble from "./MessageBubble";
import TypingIndicator from "./TypingIndicator";
import type { Conversation } from "../types/chat";

interface ChatAreaProps {
  conversation: Conversation | undefined;
  isLoading: boolean;
}

export default function ChatArea({ conversation, isLoading }: ChatAreaProps) {
  const bottomRef = useRef<HTMLDivElement>(null);
  const messages = conversation?.messages ?? [];

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  return (
    <div className="h-full overflow-y-auto">
      <div className="mx-auto flex max-w-3xl flex-col gap-6 px-4 py-8 sm:px-6">
        {messages.map((msg, i) => (
          <div
            key={msg.id}
            className="message-stagger"
            style={{ animationDelay: `${Math.min(i, 10) * 0.03}s` }}
          >
            <MessageBubble message={msg} />
          </div>
        ))}

        {isLoading && (
          <div className="typing-fade-in flex items-start gap-3">
            <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-primary text-on-primary">
              <Sparkles className="h-3.5 w-3.5" />
            </div>
            <TypingIndicator />
          </div>
        )}

        <div ref={bottomRef} />
      </div>
    </div>
  );
}
