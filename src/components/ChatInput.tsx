import { useState, useRef, useCallback, KeyboardEvent, ChangeEvent } from "react";
import { ArrowUp, Square, ImagePlus, X, ChevronDown } from "lucide-react";
import { cn } from "../utils/cn";

const MODELS = [
  { id: "llama-3.3-70b", label: "Llama 3.3 70B" },
  { id: "llama-3.2-11b-vision", label: "Llama 3.2 11B Vision" },
  { id: "llama-3.1-8b", label: "Llama 3.1 8B" },
  { id: "mixtral-8x7b", label: "Mixtral 8x7B" },
];

interface ChatInputProps {
  onSend: (message: string, image?: string, model?: string) => void;
  isLoading: boolean;
  model?: string;
  onModelChange?: (model: string) => void;
}

export default function ChatInput({ onSend, isLoading, model, onModelChange }: ChatInputProps) {
  const [input, setInput] = useState("");
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const [modelDropdownOpen, setModelDropdownOpen] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const dropdownRef = useRef<HTMLDivElement>(null);
  const isSending = useRef(false);

  const activeModel = MODELS.find((m) => m.id === model) ?? MODELS[0];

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
    onSend(trimmed, selectedImage ?? undefined, model);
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
  }, [input, selectedImage, isLoading, onSend, model]);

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

  const handleModelSelect = useCallback(
    (modelId: string) => {
      onModelChange?.(modelId);
      setModelDropdownOpen(false);
    },
    [onModelChange],
  );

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
            "relative flex flex-col",
            "rounded-2xl border border-border/60 bg-surface px-4 py-2",
            "shadow-sm shadow-black/5",
            "transition-all duration-200",
            "has-[textarea:focus]:border-primary/50 has-[textarea:focus]:shadow-md has-[textarea:focus]:shadow-primary/5",
          )}
        >
          {/* Model selector row */}
          <div className="flex items-center justify-between px-1 pb-1.5">
            <div className="relative" ref={dropdownRef}>
              <button
                onClick={() => setModelDropdownOpen((v) => !v)}
                disabled={isLoading}
                className={cn(
                  "flex items-center gap-1.5 rounded-lg px-2 py-1",
                  "text-xs text-muted-foreground/70 hover:text-foreground hover:bg-muted/50",
                  "transition-all duration-150",
                  "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                  "cursor-pointer",
                  "disabled:opacity-40 disabled:cursor-not-allowed",
                )}
                aria-label="Select model"
                aria-expanded={modelDropdownOpen}
                aria-haspopup="listbox"
              >
                <span className="font-medium">{activeModel.label}</span>
                <ChevronDown
                  className={cn(
                    "h-3 w-3 transition-transform duration-150",
                    modelDropdownOpen && "rotate-180",
                  )}
                />
              </button>

              {/* Dropdown */}
              {modelDropdownOpen && (
                <>
                  {/* Backdrop for click-outside */}
                  <div
                    className="fixed inset-0 z-40"
                    onClick={() => setModelDropdownOpen(false)}
                  />
                  <div
                    className={cn(
                      "absolute left-0 top-full z-50 mt-1 w-56",
                      "rounded-xl border border-border/60 bg-surface py-1",
                      "shadow-lg shadow-black/10",
                      "animate-in fade-in slide-in-from-top-1 duration-150",
                    )}
                    role="listbox"
                    aria-label="Available models"
                  >
                    <div className="px-3 pb-1 pt-1.5">
                      <p className="text-[10px] font-medium uppercase tracking-wider text-muted-foreground/50">
                        Select a model
                      </p>
                    </div>
                    {MODELS.map((m) => (
                      <button
                        key={m.id}
                        onClick={() => handleModelSelect(m.id)}
                        className={cn(
                          "flex w-full items-center gap-2 px-3 py-2 text-left text-sm",
                          "transition-colors duration-100",
                          "focus-visible:outline-none",
                          "cursor-pointer",
                          m.id === model
                            ? "bg-primary/10 text-primary font-medium"
                            : "text-foreground/80 hover:bg-muted/50",
                        )}
                        role="option"
                        aria-selected={m.id === model}
                      >
                        <span
                          className={cn(
                            "h-1.5 w-1.5 rounded-full shrink-0",
                            m.id === model ? "bg-primary" : "bg-transparent",
                          )}
                        />
                        {m.label}
                      </button>
                    ))}
                  </div>
                </>
              )}
            </div>
          </div>

          {/* Hidden file input */}
          <input
            ref={fileInputRef}
            type="file"
            accept="image/png,image/jpeg,image/gif,image/webp"
            onChange={handleImageSelect}
            className="hidden"
            aria-hidden="true"
          />

          <div className="flex items-end gap-2">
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
        </div>

        {/* Footer text */}
        <p className="mt-2 text-center text-[11px] text-muted-foreground/40">
          The AI may produce inaccurate information. Verify important facts.
        </p>
      </div>
    </div>
  );
}
