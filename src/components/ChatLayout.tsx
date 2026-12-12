import { useState, useCallback, useEffect, useRef } from "react";
import { AlertTriangle, X } from "lucide-react";
import { useChat } from "../hooks/useChat";
import { useTheme } from "../hooks/useTheme";
import type { Session } from "../hooks/useAuth";
import IconRail from "./IconRail";
import Sidebar from "./Sidebar";
import ChatArea from "./ChatArea";
import ChatInput, { type ChatInputHandle } from "./ChatInput";
import Welcome, { type StarterKind } from "./Welcome";
import SettingsModal from "./SettingsModal";

interface ChatLayoutProps {
  session: Session;
  onSignOut: () => void;
}

function displayName(session: Session): string | undefined {
  if (session.kind !== "user") return undefined;
  const base = session.username.split("@")[0];
  return base ? base.charAt(0).toUpperCase() + base.slice(1) : undefined;
}

export default function ChatLayout({ session, onSignOut }: ChatLayoutProps) {
  const {
    conversations,
    activeConversation,
    activeId,
    isLoading,
    error,
    send,
    newConversation,
    selectConversation,
    deleteConversation,
    clearConversations,
  } = useChat();

  const { theme, toggleTheme } = useTheme();
  const [panelOpen, setPanelOpen] = useState(false);
  const [focusSearchKey, setFocusSearchKey] = useState(0);
  const [selectedModel, setSelectedModel] = useState("llama-3.3-70b");
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [dismissedError, setDismissedError] = useState<string | null>(null);
  const inputRef = useRef<ChatInputHandle>(null);

  const isMobile = () => window.matchMedia("(max-width: 639px)").matches;
  const hasMessages = (activeConversation?.messages.length ?? 0) > 0;

  // Open the chats panel by default on wide screens
  useEffect(() => {
    if (window.matchMedia("(min-width: 1024px)").matches) setPanelOpen(true);
  }, []);

  const handleSend = useCallback(
    (message: string, image?: string, model?: string) => {
      send(message, image, model);
    },
    [send],
  );

  const handleNewChat = useCallback(() => {
    newConversation();
    if (isMobile()) setPanelOpen(false);
    requestAnimationFrame(() => inputRef.current?.focus());
  }, [newConversation]);

  const handleSelect = useCallback(
    (id: string) => {
      selectConversation(id);
      if (isMobile()) setPanelOpen(false);
    },
    [selectConversation],
  );

  const handleSearch = useCallback(() => {
    setPanelOpen(true);
    setFocusSearchKey((k) => k + 1);
  }, []);

  const handleStarter = useCallback((kind: StarterKind, prompt: string) => {
    inputRef.current?.setText(prompt);
    if (kind === "image") inputRef.current?.openImagePicker();
  }, []);

  const showError = error && error !== dismissedError;

  return (
    <div className="flex h-dvh w-full overflow-hidden bg-background text-foreground">
      <SettingsModal isOpen={isSettingsOpen} onClose={() => setIsSettingsOpen(false)} />

      <IconRail
        panelOpen={panelOpen}
        theme={theme}
        onNewChat={handleNewChat}
        onToggleChats={() => setPanelOpen((v) => !v)}
        onSearch={handleSearch}
        onOpenSettings={() => setIsSettingsOpen(true)}
        onToggleTheme={toggleTheme}
        onSignOut={onSignOut}
        userLabel={session.kind === "user" ? session.username : "guest"}
      />

      {panelOpen && (
        <Sidebar
          conversations={conversations}
          activeId={activeId}
          onSelect={handleSelect}
          onNew={handleNewChat}
          onDelete={deleteConversation}
          onClear={clearConversations}
          onClose={() => setPanelOpen(false)}
          onOpenSettings={() => setIsSettingsOpen(true)}
          focusSearchKey={focusSearchKey}
        />
      )}

      <main className="relative flex min-w-0 flex-1 flex-col">
        {hasMessages && (
          <header className="flex h-12 shrink-0 items-center border-b border-border px-5">
            <h2 className="truncate text-sm font-semibold text-foreground">
              {activeConversation?.title || "New chat"}
            </h2>
          </header>
        )}

        {showError && (
          <div className="absolute inset-x-0 top-3 z-20 mx-auto w-[min(640px,calc(100%-2rem))]">
            <div className="flex items-start gap-2.5 rounded-xl border border-destructive/30 bg-surface px-4 py-3 text-sm shadow-lg">
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-destructive" />
              <div className="min-w-0 flex-1">
                <p className="font-semibold text-foreground">Something went wrong</p>
                <p className="mt-0.5 text-xs text-muted-foreground">{error}</p>
              </div>
              <button
                onClick={() => setDismissedError(error)}
                className="text-muted-foreground hover:text-foreground cursor-pointer"
                aria-label="Dismiss"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          </div>
        )}

        {hasMessages ? (
          <>
            <div className="min-h-0 flex-1">
              <ChatArea conversation={activeConversation} isLoading={isLoading} />
            </div>
            <div className="mx-auto w-full max-w-3xl px-4 pb-4 pt-2 sm:px-6">
              <ChatInput
                ref={inputRef}
                onSend={handleSend}
                isLoading={isLoading}
                model={selectedModel}
                onModelChange={setSelectedModel}
              />
            </div>
          </>
        ) : (
          <div className="flex flex-1 items-center justify-center overflow-y-auto px-4 py-10 sm:px-8">
            <div className="w-full max-w-3xl">
              <Welcome name={displayName(session)} onPick={handleStarter} />
              <div className="mt-6">
                <ChatInput
                  ref={inputRef}
                  onSend={handleSend}
                  isLoading={isLoading}
                  model={selectedModel}
                  onModelChange={setSelectedModel}
                />
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
