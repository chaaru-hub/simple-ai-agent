import { useState, useRef, useCallback, KeyboardEvent } from "react";
import { ArrowUp, Square } from "lucide-react";
import { cn } from "../utils/cn";

interface ChatInputProps {
  onSend: (message: string) => void;
  isLoading: boolean;
}

export default function ChatInput({ onSend, isLoading }: ChatInputProps) {
  const [input, setInput] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const isSending = useRef(false);

  const handleSubmit = useCallback(() => {
    if (isSending.current || isLoading) return;
    const trimmed = input.trim();
    if (!trimmed) return;

    isSending.current = true;
    onSend(trimmed);
    setInput("");

    // Reset textarea height
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }

    // Release the sending lock after React has had a chance
    // to process the state update (which will flip isLoading to true)
    requestAnimationFrame(() => {
      isSending.current = false;
    });
  }, [input, isLoading, onSend]);

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const adjustHeight = () => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 200) + "px";
  };

  return (
    <div className="border-t border-border/40 bg-gradient-to-t from-background via-background to-transparent pt-2 pb-4">
      <div className="mx-auto max-w-3xl px-4 sm:px-6">
        {/* Input container */}
        <div
          className={cn(
            "relative flex items-end gap-2",
            "rounded-2xl border border-border/60 bg-surface px-4 py-2.5",
            "shadow-sm shadow-black/5",
            "transition-all duration-200",
            "has-[textarea:focus]:border-primary/50 has-[textarea:focus]:shadow-md has-[textarea:focus]:shadow-primary/5",
          )}
        >
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => {
              setInput(e.target.value);
              adjustHeight();
            }}
            onKeyDown={handleKeyDown}
            placeholder="Message AI Agent..."
            rows={1}
            disabled={isLoading}
            className={cn(
              "flex-1 resize-none bg-transparent py-1 pr-2",
              "text-sm leading-relaxed text-foreground placeholder:text-muted-foreground/50",
              "transition-colors duration-200",
              "focus:outline-none",
              "disabled:opacity-50 disabled:cursor-not-allowed",
            )}
            aria-label="Message input"
          />

          <button
            onClick={handleSubmit}
            disabled={!input.trim() || isLoading}
            className={cn(
              "flex h-8 w-8 shrink-0 items-center justify-center rounded-xl",
              "transition-all duration-200 active:scale-[0.93]",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              "cursor-pointer",
              isLoading
                ? "bg-destructive/10 text-destructive hover:bg-destructive/20"
                : input.trim()
                  ? "bg-primary text-on-primary hover:opacity-90 shadow-sm"
                  : "bg-muted text-muted-foreground cursor-not-allowed",
            )}
            aria-label={isLoading ? "Stop generating" : "Send message"}
            title={isLoading ? "Stop" : "Send"}
          >
            {isLoading ? (
              <Square className="h-4 w-4 fill-current" />
            ) : (
              <ArrowUp className="h-4 w-4" />
            )}
          </button>
        </div>

        {/* Footer text */}
        <p className="mt-2 text-center text-[11px] text-muted-foreground/40">
          The AI may produce inaccurate information. Verify important facts.
        </p>
      </div>
    </div>
  );
}
