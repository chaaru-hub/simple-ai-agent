import { useRef, useEffect } from "react";
import {
  Sparkles,
  Lightbulb,
  Calculator,
  Code,
  BookOpen,
} from "lucide-react";
import { cn } from "../utils/cn";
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

        <div className="grid w-full max-w-lg gap-3 sm:grid-cols-2">
          {suggestions.map((s, i) => (
            <SuggestionCard
              key={s.text}
              {...s}
              style={{ animationDelay: `${i * 0.04}s` }}
            />
          ))}
        </div>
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

        {isLoading && (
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

const suggestions = [
  {
    icon: Lightbulb,
    text: "What is the capital of France?",
    description: "General knowledge",
  },
  {
    icon: Calculator,
    text: "Calculate 15 × 7 + 42",
    description: "Math problem",
  },
  {
    icon: Code,
    text: "Write a Python function for Fibonacci",
    description: "Code generation",
  },
  {
    icon: BookOpen,
    text: "Explain recursion in simple terms",
    description: "Concept explanation",
  },
];

function SuggestionCard({
  icon: Icon,
  text,
  description,
  style,
}: {
  icon: React.ComponentType<{ className?: string }>;
  text: string;
  description: string;
  style?: React.CSSProperties;
}) {
  return (
    <button
      onClick={() => {
        const event = new CustomEvent("suggestion-click", { detail: text });
        window.dispatchEvent(event);
      }}
      style={style}
      className={cn(
        "group flex flex-col gap-2 rounded-xl border border-border bg-surface p-4 text-left",
        "transition-all duration-200",
        "hover:border-primary/30 hover:shadow-sm hover:-translate-y-0.5",
        "active:scale-[0.98]",
        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
        "cursor-pointer",
      )}
    >
      <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10 text-primary transition-colors duration-200 group-hover:bg-primary/15">
        <Icon className="h-4 w-4" />
      </div>
      <p className="text-sm font-medium text-foreground">{text}</p>
      <p className="text-[11px] text-muted-foreground">{description}</p>
    </button>
  );
}