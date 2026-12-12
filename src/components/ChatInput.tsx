import {
  useState,
  useRef,
  useCallback,
  useImperativeHandle,
  forwardRef,
  type KeyboardEvent,
  type ChangeEvent,
} from "react";
import { ArrowUp, ImagePlus, X, ChevronDown, Check, Loader2 } from "lucide-react";
import { cn } from "../utils/cn";

const MODELS = [
  { id: "llama-3.3-70b", label: "Llama 3.3 70B" },
  { id: "llama-3.2-11b-vision", label: "Llama 3.2 11B Vision" },
  { id: "llama-3.1-8b", label: "Llama 3.1 8B" },
  { id: "mixtral-8x7b", label: "Mixtral 8x7B" },
];

export interface ChatInputHandle {
  setText: (text: string) => void;
  openImagePicker: () => void;
  focus: () => void;
}

interface ChatInputProps {
  onSend: (message: string, image?: string, model?: string) => void;
  isLoading: boolean;
  model?: string;
  onModelChange?: (model: string) => void;
}

const pillClass = cn(
  "flex h-7 items-center gap-1.5 rounded-full px-3 text-xs font-semibold",
  "transition-colors duration-150",
  "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
  "cursor-pointer disabled:cursor-not-allowed disabled:opacity-50",
);

const ChatInput = forwardRef<ChatInputHandle, ChatInputProps>(function ChatInput(
  { onSend, isLoading, model, onModelChange },
  ref,
) {
  const [input, setInput] = useState("");
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const [menuOpen, setMenuOpen] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const isSending = useRef(false);

  const activeModel = MODELS.find((m) => m.id === model) ?? MODELS[0];

  const adjustHeight = () => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 220) + "px";
  };

  useImperativeHandle(ref, () => ({
    setText(text: string) {
      setInput(text);
      requestAnimationFrame(() => {
        const el = textareaRef.current;
        if (!el) return;
        adjustHeight();
        el.focus();
        el.setSelectionRange(text.length, text.length);
      });
    },
    openImagePicker() {
      fileInputRef.current?.click();
    },
    focus() {
      textareaRef.current?.focus();
    },
  }));

  const handleImageSelect = useCallback((e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file) return;
    const allowed = ["image/png", "image/jpeg", "image/gif", "image/webp"];
    if (!allowed.includes(file.type)) return;
    const reader = new FileReader();
    reader.onload = () => {
      setSelectedImage(reader.result as string);
      textareaRef.current?.focus();
    };
    reader.readAsDataURL(file);
  }, []);

  const canSend = (!!input.trim() || !!selectedImage) && !isLoading;

  const handleSubmit = useCallback(() => {
    if (isSending.current || isLoading) return;
    const trimmed = input.trim();
    if (!trimmed && !selectedImage) return;

    isSending.current = true;
    onSend(trimmed, selectedImage ?? undefined, model);
    setInput("");
    setSelectedImage(null);
    if (textareaRef.current) textareaRef.current.style.height = "auto";
    requestAnimationFrame(() => {
      isSending.current = false;
    });
  }, [input, selectedImage, isLoading, onSend, model]);

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="w-full">
      <div
        className={cn(
          "rounded-2xl border border-border bg-surface p-3",
          "shadow-lg shadow-black/[0.04]",
          "transition-all duration-200",
          "has-[textarea:focus]:border-primary/50 has-[textarea:focus]:ring-4 has-[textarea:focus]:ring-primary/10",
        )}
      >
        {selectedImage && (
          <div className="relative mb-2 ml-1 inline-block">
            <img
              src={selectedImage}
              alt="Upload preview"
              className="h-16 w-16 rounded-lg border border-border object-cover"
            />
            <button
              onClick={() => setSelectedImage(null)}
              className="absolute -right-2 -top-2 flex h-5 w-5 items-center justify-center rounded-full bg-foreground text-background shadow cursor-pointer"
              aria-label="Remove image"
              title="Remove image"
            >
              <X className="h-3 w-3" />
            </button>
          </div>
        )}

        <textarea
          ref={textareaRef}
          value={input}
          onChange={(e) => {
            setInput(e.target.value);
            adjustHeight();
          }}
          onKeyDown={handleKeyDown}
          placeholder="Message AI Agent..."
          rows={2}
          className={cn(
            "block w-full resize-none bg-transparent px-1.5 pb-2 pt-0.5",
            "text-sm leading-relaxed text-foreground placeholder:text-muted-foreground/70",
            "focus:outline-none",
          )}
          aria-label="Message input"
        />

        <input
          ref={fileInputRef}
          type="file"
          accept="image/png,image/jpeg,image/gif,image/webp"
          onChange={handleImageSelect}
          className="hidden"
          aria-hidden="true"
          tabIndex={-1}
        />

        <div className="flex items-center gap-2">
          {/* Model pill */}
          <div className="relative">
            <button
              onClick={() => setMenuOpen((v) => !v)}
              disabled={isLoading}
              className={cn(pillClass, "bg-pill text-on-pill hover:opacity-90")}
              aria-label="Select model"
              aria-expanded={menuOpen}
              aria-haspopup="listbox"
            >
              {activeModel.label}
              <ChevronDown className={cn("h-3 w-3 transition-transform", menuOpen && "rotate-180")} />
            </button>

            {menuOpen && (
              <>
                <div className="fixed inset-0 z-40" onClick={() => setMenuOpen(false)} />
                <div
                  className="absolute bottom-full left-0 z-50 mb-2 w-56 rounded-xl border border-border bg-surface p-1 shadow-xl shadow-black/15"
                  role="listbox"
                  aria-label="Available models"
                >
                  <p className="px-2.5 pb-1 pt-1.5 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
                    Model
                  </p>
                  {MODELS.map((m) => (
                    <button
                      key={m.id}
                      onClick={() => {
                        onModelChange?.(m.id);
                        setMenuOpen(false);
                      }}
                      className={cn(
                        "flex w-full items-center justify-between rounded-lg px-2.5 py-2 text-left text-xs cursor-pointer",
                        m.id === activeModel.id
                          ? "bg-primary/10 font-semibold text-primary"
                          : "text-foreground hover:bg-muted",
                      )}
                      role="option"
                      aria-selected={m.id === activeModel.id}
                    >
                      {m.label}
                      {m.id === activeModel.id && <Check className="h-3.5 w-3.5" />}
                    </button>
                  ))}
                </div>
              </>
            )}
          </div>

          {/* Attach pill */}
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={isLoading}
            className={cn(
              pillClass,
              "border",
              selectedImage
                ? "border-primary/40 bg-primary/10 text-primary"
                : "border-border text-foreground hover:bg-muted",
            )}
            aria-label="Attach image"
          >
            <ImagePlus className="h-3.5 w-3.5" />
            Attach image
          </button>

          <button
            onClick={handleSubmit}
            disabled={!canSend}
            className={cn(
              "ml-auto flex h-8 w-8 items-center justify-center rounded-lg",
              "transition-all duration-150 active:scale-95",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              canSend || isLoading
                ? "bg-primary text-on-primary shadow-md shadow-primary/30 hover:opacity-90 cursor-pointer"
                : "bg-primary/40 text-on-primary cursor-not-allowed",
            )}
            aria-label={isLoading ? "Waiting for reply" : "Send message"}
            title={isLoading ? "Waiting for reply" : "Send"}
          >
            {isLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <ArrowUp className="h-4 w-4" />}
          </button>
        </div>
      </div>

      <p className="mt-2.5 text-center text-[11px] text-muted-foreground/80">
        AI can make mistakes. Check important facts.
      </p>
    </div>
  );
});

export default ChatInput;
