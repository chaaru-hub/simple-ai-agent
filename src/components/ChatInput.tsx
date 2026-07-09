import { useState, useRef, useCallback, KeyboardEvent, ChangeEvent } from "react";
import { ArrowUp, Square, ImagePlus, X } from "lucide-react";
import { cn } from "../utils/cn";

interface ChatInputProps {
  onSend: (message: string, image?: string) => void;
  isLoading: boolean;
}

export default function ChatInput({ onSend, isLoading }: ChatInputProps) {
  const [input, setInput] = useState("");
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const isSending = useRef(false);

  const handleImageSelect = useCallback((e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    // Validate file type
    const allowed = ["image/png", "image/jpeg", "image/gif", "image/webp"];
    if (!allowed.includes(file.type)) {
      return;
    }

    const reader = new FileReader();
    reader.onload = () => {
      setSelectedImage(reader.result as string);
    };
    reader.readAsDataURL(file);

    // Reset input so the same file can be re-selected
    e.target.value = "";
  }, []);

  const clearImage = useCallback(() => {
    setSelectedImage(null);
  }, []);

  const handleSubmit = useCallback(() => {
    if (isSending.current || isLoading) return;
    const trimmed = input.trim();
    if (!trimmed && !selectedImage) return;

    isSending.current = true;
    onSend(trimmed, selectedImage ?? undefined);
    setInput("");
    setSelectedImage(null);

    // Reset textarea height
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }

    // Release the sending lock after React has had a chance
    // to process the state update (which will flip isLoading to true)
    requestAnimationFrame(() => {
      isSending.current = false;
    });
  }, [input, selectedImage, isLoading, onSend]);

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
        {/* Image preview */}
        {selectedImage && (
          <div className="relative mb-2 inline-block">
            <img
              src={selectedImage}
              alt="Upload preview"
              className="h-20 w-20 rounded-lg object-cover border border-border/60 shadow-sm"
            />
            <button
              onClick={clearImage}
              className="absolute -top-2 -right-2 flex h-5 w-5 items-center justify-center rounded-full bg-destructive text-destructive-foreground shadow-sm transition-all duration-150 hover:scale-110 active:scale-95 cursor-pointer"
              aria-label="Remove image"
              title="Remove image"
            >
              <X className="h-3 w-3" />
            </button>
          </div>
        )}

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
          {/* Hidden file input */}
          <input
            ref={fileInputRef}
            type="file"
            accept="image/png,image/jpeg,image/gif,image/webp"
            onChange={handleImageSelect}
            className="hidden"
            aria-hidden="true"
          />

          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={isLoading}
            className={cn(
              "flex h-8 w-8 shrink-0 items-center justify-center rounded-xl",
              "transition-all duration-150 active:scale-[0.93]",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              "cursor-pointer",
              selectedImage
                ? "text-primary bg-primary/10"
                : "text-muted-foreground hover:text-foreground hover:bg-muted/50",
              "disabled:opacity-40 disabled:cursor-not-allowed",
            )}
            aria-label="Attach image"
            title="Attach image"
          >
            <ImagePlus className="h-4 w-4" />
          </button>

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
