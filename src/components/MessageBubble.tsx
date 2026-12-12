import { useMemo, useState, useCallback } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { Components } from "react-markdown";
import { Sparkles, Copy, Check } from "lucide-react";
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
        "text-muted-foreground hover:text-foreground hover:bg-muted",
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
        <pre className="overflow-x-auto rounded-xl border border-border p-4 text-sm">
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

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  const formattedTime = useMemo(() => {
    const date = new Date(message.timestamp);
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }, [message.timestamp]);

  if (isUser) {
    return (
      <div className="flex w-full flex-col items-end">
        <div className="max-w-[85%] rounded-2xl rounded-br-md bg-chat-user px-4 py-2.5 text-sm leading-relaxed text-on-primary sm:max-w-[75%]">
          {message.image && (
            <img
              src={message.image}
              alt="Attached image"
              className="mb-2 max-h-60 max-w-full rounded-lg object-cover"
            />
          )}
          {message.content && message.content !== "[Image attached]" && (
            <p className="whitespace-pre-wrap">{message.content}</p>
          )}
        </div>
        <p className="mr-1 mt-1 text-[11px] text-muted-foreground/70">{formattedTime}</p>
      </div>
    );
  }

  return (
    <div className="flex w-full items-start gap-3">
      <div className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-primary text-on-primary">
        <Sparkles className="h-3.5 w-3.5" />
      </div>
      <div className="min-w-0 flex-1">
        <div className="markdown-content text-sm leading-relaxed text-foreground">
          <ReactMarkdown components={markdownComponents} remarkPlugins={[remarkGfm]}>
            {message.content}
          </ReactMarkdown>
        </div>
        <p className="mt-1.5 text-[11px] text-muted-foreground/70">AI Agent · {formattedTime}</p>
      </div>
    </div>
  );
}
