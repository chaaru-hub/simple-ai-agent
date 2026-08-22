import { useState, useCallback, useEffect } from "react";
import { Menu, Sparkles, Settings } from "lucide-react";
import { cn } from "../utils/cn";
import { useChat } from "../hooks/useChat";
import { useTheme } from "../hooks/useTheme";
import Sidebar from "./Sidebar";
import ChatArea from "./ChatArea";
import ChatInput from "./ChatInput";
import ThemeToggle from "./ThemeToggle";
import SettingsModal from "./SettingsModal";

export default function ChatLayout() {
  const {
    conversations,
    activeConversation,
    isLoading,
    error,
    send,
    newConversation,
    selectConversation,
    deleteConversation,
    clearConversations,
  } = useChat();

  const { theme, toggleTheme } = useTheme();
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [selectedModel, setSelectedModel] = useState("llama-3.3-70b");
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);

  // Listen for suggestion clicks from ChatArea
  useEffect(() => {
    const handler = (e: Event) => {
      const detail = (e as CustomEvent).detail;
      if (typeof detail === "string") {
        send(detail);
      }
    };
    window.addEventListener("suggestion-click", handler);
    return () => window.removeEventListener("suggestion-click", handler);
  }, [send]);

  const handleSend = useCallback(
    (message: string, image?: string, model?: string) => {
      send(message, image, model);
    },
    [send],
  );

  // Auto-close sidebar on mobile
  useEffect(() => {
    const mq = window.matchMedia("(max-width: 639px)");
    if (mq.matches) {
      setSidebarOpen(false);
    }
    const handler = (e: MediaQueryListEvent) => {
      if (e.matches) setSidebarOpen(false);
      else setSidebarOpen(true);
    };
    mq.addEventListener("change", handler);
    return () => mq.removeEventListener("change", handler);
  }, []);

  return (
    <div className="relative flex h-screen w-full overflow-hidden bg-background">
      {/* Settings Modal */}
      <SettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
      />

      {/* Sidebar */}
      <Sidebar
        conversations={conversations}
        activeId={activeConversation?.id ?? null}
        onSelect={selectConversation}
        onNew={newConversation}
        onDelete={deleteConversation}
        onClear={clearConversations}
        isOpen={sidebarOpen}
        onToggle={() => setSidebarOpen((v) => !v)}
        onOpenSettings={() => setIsSettingsOpen(true)}
      />

      {/* Main chat area */}
      <div className="flex flex-1 flex-col min-w-0">
        {/* Minimal header — barely there, like ChatGPT */}
        <header
          className={cn(
            "flex items-center justify-between px-4 py-2",
            "bg-background/80 backdrop-blur-sm",
          )}
        >
          <div className="flex items-center gap-2">
            <button
              onClick={() => setSidebarOpen((v) => !v)}
              className={cn(
                "flex h-8 w-8 items-center justify-center rounded-lg sm:hidden",
                "text-muted-foreground hover:text-foreground hover:bg-muted",
                "transition-colors duration-150",
                "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                "cursor-pointer",
              )}
              aria-label="Toggle sidebar"
            >
              <Menu className="h-4 w-4" />
            </button>

            {/* Model name badge, very subtle */}
            <div className="flex items-center gap-2">
              <div className="flex h-6 w-6 items-center justify-center rounded-lg bg-primary/10">
                <Sparkles className="h-3.5 w-3.5 text-primary" />
              </div>
              <span className="text-sm font-medium text-foreground/70">
                Simple AI Agent
              </span>
            </div>
          </div>

          <div className="flex items-center gap-1">
            <button
              onClick={() => setIsSettingsOpen(true)}
              className={cn(
                "flex h-8 items-center gap-1.5 rounded-lg px-2.5",
                "text-sm text-muted-foreground hover:text-foreground hover:bg-muted",
                "transition-colors duration-150",
                "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                "cursor-pointer",
              )}
              aria-label="API Settings"
              title="API Settings"
            >
              <Settings className="h-4 w-4" />
              <span className="hidden sm:inline">Settings</span>
            </button>
            <button
              onClick={newConversation}
              className={cn(
                "hidden sm:flex h-8 items-center gap-1.5 rounded-lg px-3",
                "text-sm text-muted-foreground hover:text-foreground hover:bg-muted",
                "transition-colors duration-150",
                "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                "cursor-pointer",
              )}
            >
              <Sparkles className="h-3.5 w-3.5" />
              <span>New chat</span>
            </button>
            <ThemeToggle theme={theme} onToggle={toggleTheme} />
          </div>
        </header>

        {/* Error banner */}
        {error && (
          <div className="mx-auto w-full max-w-3xl px-4 pt-2 sm:px-6">
            <div className="flex items-start gap-2 rounded-xl border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm text-destructive">
              <span className="mt-0.5 shrink-0">⚠️</span>
              <div className="flex-1">
                <p className="font-medium">Connection error</p>
                <p className="mt-0.5 text-destructive/80">{error}</p>
              </div>
              <p className="shrink-0 text-[11px] text-destructive/50">
                Make sure the Python backend is running on port 8001
              </p>
            </div>
          </div>
        )}

        {/* Messages area — scrollable, fills remaining space */}
        <div className="flex-1 overflow-hidden">
          <ChatArea
            conversation={activeConversation}
            isLoading={isLoading}
          />
        </div>

        {/* Input area */}
        <ChatInput
          onSend={handleSend}
          isLoading={isLoading}
          model={selectedModel}
          onModelChange={setSelectedModel}
        />
      </div>
    </div>
  );
}