import { useMemo, useEffect, useRef, useState } from "react";
import { MessageSquare, Trash2, Search, PanelLeftClose, Settings, Sparkles } from "lucide-react";
import { cn } from "../utils/cn";
import type { Conversation } from "../types/chat";

interface SidebarProps {
  conversations: Conversation[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onNew: () => void;
  onDelete: (id: string) => void;
  onClear: () => void;
  onClose: () => void;
  onOpenSettings: () => void;
  /** Changes each time the search field should take focus. */
  focusSearchKey: number;
}

const DAY = 86_400_000;

function groupConversations(conversations: Conversation[]) {
  const now = Date.now();
  const buckets: Record<string, Conversation[]> = {
    Today: [],
    Yesterday: [],
    "This week": [],
    Older: [],
  };
  conversations.forEach((c) => {
    const diff = now - c.updatedAt;
    if (diff < DAY) buckets.Today.push(c);
    else if (diff < 2 * DAY) buckets.Yesterday.push(c);
    else if (diff < 7 * DAY) buckets["This week"].push(c);
    else buckets.Older.push(c);
  });
  return Object.entries(buckets)
    .filter(([, convs]) => convs.length > 0)
    .map(([label, convs]) => ({ label, convs }));
}

export default function Sidebar({
  conversations,
  activeId,
  onSelect,
  onNew,
  onDelete,
  onClear,
  onClose,
  onOpenSettings,
  focusSearchKey,
}: SidebarProps) {
  const [query, setQuery] = useState("");
  const searchRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (focusSearchKey > 0) searchRef.current?.focus();
  }, [focusSearchKey]);

  const grouped = useMemo(() => {
    const q = query.trim().toLowerCase();
    const list = q
      ? conversations.filter((c) => c.title.toLowerCase().includes(q))
      : conversations;
    return groupConversations(list);
  }, [conversations, query]);

  return (
    <>
      {/* Mobile overlay */}
      <div
        className="fixed inset-0 z-30 bg-black/40 backdrop-blur-[2px] sm:hidden"
        onClick={onClose}
        aria-hidden="true"
      />

      <aside
        className={cn(
          "panel-enter fixed inset-y-0 left-14 z-40 flex w-72 flex-col",
          "border-r border-border bg-sidebar text-sidebar-text",
          "sm:relative sm:left-0 sm:z-0",
        )}
        aria-label="Your chats"
      >
        {/* Header */}
        <div className="flex items-center justify-between px-4 pt-4 pb-3">
          <h2 className="text-sm font-bold text-sidebar-text">Your chats</h2>
          <button
            onClick={onClose}
            className={cn(
              "flex h-7 w-7 items-center justify-center rounded-md",
              "text-sidebar-foreground hover:bg-sidebar-hover hover:text-sidebar-text",
              "transition-colors duration-150",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              "cursor-pointer",
            )}
            aria-label="Close chats panel"
            title="Close"
          >
            <PanelLeftClose className="h-4 w-4" />
          </button>
        </div>

        {/* Search */}
        <div className="px-3 pb-3">
          <label className="relative block">
            <Search className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-sidebar-foreground/70" />
            <input
              ref={searchRef}
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => e.key === "Escape" && setQuery("")}
              placeholder="Search chats"
              className={cn(
                "w-full rounded-lg border border-border bg-background py-2 pl-8 pr-3 text-xs",
                "text-sidebar-text placeholder:text-sidebar-foreground/70",
                "focus:outline-none focus:border-primary/60 focus:ring-2 focus:ring-primary/20",
              )}
              aria-label="Search chats"
            />
          </label>
        </div>

        {/* List */}
        <div className="flex-1 overflow-y-auto px-2 pb-2">
          {conversations.length === 0 ? (
            <div className="flex flex-col items-center px-4 py-14 text-center">
              <Sparkles className="mb-3 h-6 w-6 text-sidebar-foreground/40" />
              <p className="text-xs text-sidebar-foreground">No chats yet</p>
              <button
                onClick={onNew}
                className="mt-2 text-xs font-semibold text-primary hover:underline cursor-pointer"
              >
                Start a new one
              </button>
            </div>
          ) : grouped.length === 0 ? (
            <p className="px-3 py-8 text-center text-xs text-sidebar-foreground">
              No chats match “{query}”
            </p>
          ) : (
            grouped.map((group) => (
              <div key={group.label} className="mb-2">
                <p className="px-2.5 pb-1 pt-2 text-[11px] font-semibold text-sidebar-foreground/80">
                  {group.label}
                </p>
                {group.convs.map((conv) => {
                  const active = conv.id === activeId;
                  return (
                    <div key={conv.id} className="group relative">
                      <button
                        onClick={() => onSelect(conv.id)}
                        className={cn(
                          "flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 pr-9 text-left",
                          "transition-colors duration-150",
                          "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                          "cursor-pointer",
                          active
                            ? "bg-sidebar-active text-sidebar-text"
                            : "text-sidebar-foreground hover:bg-sidebar-hover hover:text-sidebar-text",
                        )}
                        aria-current={active ? "page" : undefined}
                        title={conv.title}
                      >
                        <MessageSquare
                          className={cn("h-3.5 w-3.5 shrink-0", active ? "text-primary" : "opacity-70")}
                        />
                        <span className={cn("truncate text-xs", active ? "font-semibold" : "font-medium")}>
                          {conv.title}
                        </span>
                      </button>
                      <button
                        onClick={() => onDelete(conv.id)}
                        className={cn(
                          "absolute right-1.5 top-1/2 -translate-y-1/2",
                          "flex h-6 w-6 items-center justify-center rounded-md",
                          "opacity-0 group-hover:opacity-100 focus-visible:opacity-100",
                          "text-sidebar-foreground hover:bg-destructive/10 hover:text-destructive",
                          "transition-opacity duration-150",
                          "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                          "cursor-pointer",
                        )}
                        aria-label={`Delete chat: ${conv.title}`}
                        title="Delete chat"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  );
                })}
              </div>
            ))
          )}
        </div>

        {/* Footer */}
        <div className="space-y-1 border-t border-border p-2">
          {conversations.length > 0 && (
            <button
              onClick={() => {
                if (window.confirm("Delete all chats? This can't be undone.")) onClear();
              }}
              className={cn(
                "flex w-full items-center gap-2 rounded-lg px-2.5 py-2 text-xs font-medium",
                "text-sidebar-foreground hover:bg-destructive/10 hover:text-destructive",
                "transition-colors duration-150 cursor-pointer",
                "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              )}
            >
              <Trash2 className="h-3.5 w-3.5" />
              Clear all chats
            </button>
          )}
          <button
            onClick={onOpenSettings}
            className={cn(
              "flex w-full items-center gap-2 rounded-lg border border-border bg-background px-2.5 py-2 text-xs font-semibold",
              "text-sidebar-text hover:bg-sidebar-hover",
              "transition-colors duration-150 cursor-pointer",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
            )}
          >
            <Settings className="h-3.5 w-3.5" />
            API settings
          </button>
        </div>
      </aside>
    </>
  );
}
