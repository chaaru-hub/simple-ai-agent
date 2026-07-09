import { useMemo, useState, useCallback } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { Components } from "react-markdown";
import { User, Copy, Check } from "lucide-react";
import { cn } from "../utils/cn";
import type { Message } from "../types/chat";

interface MessageBubbleProps {
  message: Message;
}

function CopyButton({ code }: { code: string }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = useCallback(async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // fallback
      const ta = document.createElement("textarea");
      ta.value = code;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      document.body.removeChild(ta);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  }, [code]);

  return (
    <button
      onClick={handleCopy}
      className={cn(
        "absolute right-2 top-2 flex h-7 w-7 items-center justify-center rounded-md",
        "text-white/40 hover:text-white/80 hover:bg-white/10",
        "transition-all duration-150 active:scale-[0.93]",
        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
        "cursor-pointer",
      )}
      aria-label={copied ? "Copied" : "Copy code"}
      title={copied ? "Copied" : "Copy code"}
    >
      {copied ? (
        <Check className="h-3.5 w-3.5 text-accent" />
      ) : (
        <Copy className="h-3.5 w-3.5" />
      )}
    </button>
  );
}

const markdownComponents: Components = {
  code({ className, children, ...props }) {
    const isInline = !className;
    const codeString = String(children).replace(/\n$/, "");

    if (isInline) {
      return (
        <code className="font-mono text-sm" {...props}>
          {children}
        </code>
      );
    }

    return (
      <div className="group relative">
        <CopyButton code={codeString} />
        <pre className="overflow-x-auto rounded-lg border border-border bg-black/10 p-4 text-sm dark:bg-white/5">
          <code className={className} {...props}>
            {children}
          </code>
        </pre>
      </div>
    );
  },
  a({ href, children, ...props }) {
    return (
      <a
        href={href}
        target="_blank"
        rel="noopener noreferrer"
        {...props}
      >
        {children}
      </a>
    );
  },
};

function SparkleIcon() {
  return (
    <svg
      className="h-3.5 w-3.5"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M12 3a6 6 0 0 0 9 9 6 6 0 0 0-9 9 6 6 0 0 0-9-9 6 6 0 0 0 9-9Z" />
    </svg>
  );
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  const formattedTime = useMemo(() => {
    const date = new Date(message.timestamp);
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }, [message.timestamp]);

  return (
    <div className={cn("flex w-full gap-3", isUser ? "justify-end" : "justify-start")}>
      {/* AI Avatar (only for assistant) */}
      {!isUser && (
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-primary/20 to-secondary/20 ring-1 ring-primary/20 mt-1">
          <SparkleIcon />
        </div>
      )}

      {/* Bubble + timestamp */}
      <div className={cn("max-w-[85%] sm:max-w-[75%]")}>
        <div
          className={cn(
            "inline-block px-4 py-2.5 text-sm leading-relaxed",
            "transition-colors duration-200",
            isUser
              ? "bg-chat-user text-on-primary rounded-2xl rounded-br-sm"
              : "bg-chat-ai text-foreground rounded-2xl rounded-bl-sm border border-border/50",
          )}
        >
          {isUser ? (
            <>
              {message.image && (
                <img
                  src={message.image}
                  alt="Attached image"
                  className="mb-2 max-w-full rounded-lg border border-border/40 object-cover"
                  style={{ maxHeight: "240px" }}
                />
              )}
              {message.content && (
                <p className="whitespace-pre-wrap">{message.content}</p>
              )}
            </>
          ) : (
            <div className="markdown-content">
              <ReactMarkdown
                components={markdownComponents}
                remarkPlugins={[remarkGfm]}
              >
                {message.content}
              </ReactMarkdown>
            </div>
          )}
        </div>

        {/* Timestamp */}
        <p
          className={cn(
            "mt-1 text-[11px] text-muted-foreground/50",
            isUser ? "text-right mr-1" : "ml-1",
          )}
        >
          {isUser ? "You · " : "AI · "}
          {formattedTime}
        </p>
      </div>

      {/* User Avatar */}
      {isUser && (
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-chat-user ring-1 ring-chat-user/30 mt-1">
          <User className="h-4 w-4 text-on-primary" />
        </div>
      )}
    </div>
  );
}
