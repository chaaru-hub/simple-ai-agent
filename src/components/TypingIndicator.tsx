import { cn } from "../utils/cn";

export default function TypingIndicator() {
  return (
    <div
      className={cn(
        "flex items-center gap-1 px-4 py-3.5",
        "rounded-2xl rounded-bl-md w-fit",
        "bg-chat-ai border border-border/50",
      )}
      role="status"
      aria-label="AI is typing"
    >
      <span className="typing-dot h-2 w-2 rounded-full bg-primary/60" />
      <span className="typing-dot h-2 w-2 rounded-full bg-primary/60" />
      <span className="typing-dot h-2 w-2 rounded-full bg-primary/60" />
    </div>
  );
}