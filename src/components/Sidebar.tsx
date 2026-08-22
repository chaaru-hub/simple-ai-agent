import { useMemo, useCallback } from "react";
import {
  MessageSquare,
  Plus,
  Trash2,
  ChevronLeft,
  ChevronRight,
  X,
  Sparkles,
  Settings,
} from "lucide-react";
import { cn } from "../utils/cn";
import type { Conversation } from "../types/chat";

interface SidebarProps {
  conversations: Conversation[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onNew: () => void;
  onDelete: (id: string) => void;
  onClear: () => void;
  isOpen: boolean;
  onToggle: () => void;
  onOpenSettings?: () => void;
}


function formatDate(ts: number): string {
  const now = Date.now();
  const diff = now - ts;
  const day = 86_400_000;

  if (diff < day) return "Today";
  if (diff < 2 * day) return "Yesterday";
  if (diff < 7 * day) return "This week";

  const date = new Date(ts);
  return date.toLocaleDateString([], { month: "short", day: "numeric" });
}

export default function Sidebar({
  conversations,
  activeId,
  onSelect,
  onNew,
  onDelete,
  onClear,
  isOpen,
  onToggle,
  onOpenSettings,
}: SidebarProps) {
  const grouped = useMemo(() => {
    const now = Date.now();
    const day = 86_400_000;
    const groups: { label: string; convs: Conversation[] }[] = [];
    const today: Conversation[] = [];
    const yesterday: Conversation[] = [];
    const thisWeek: Conversation[] = [];
    const older: Conversation[] = [];

    conversations.forEach((c) => {
      const diff = now - c.updatedAt;
      if (diff < day) today.push(c);
      else if (diff < 2 * day) yesterday.push(c);
      else if (diff < 7 * day) thisWeek.push(c);
      else older.push(c);
    });

    if (today.length) groups.push({ label: "Today", convs: today });
    if (yesterday.length) groups.push({ label: "Yesterday", convs: yesterday });
    if (thisWeek.length) groups.push({ label: "This week", convs: thisWeek });
    if (older.length) groups.push({ label: "Older", convs: older });

    return groups;
  }, [conversations]);

  const handleDelete = useCallback(
    (e: React.MouseEvent, id: string) => {
      e.stopPropagation();
      onDelete(id);
    },
    [onDelete],
  );

  return (
    <>
      {/* Mobile overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 z-30 bg-black/50 backdrop-blur-sm sm:hidden"
          onClick={onToggle}
          aria-hidden="true"
        />
      )}

      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-40 flex flex-col",
          "bg-sidebar text-sidebar-text",
          "transition-all duration-300 ease-out",
          isOpen ? "w-80 translate-x-0" : "w-0 -translate-x-full",
          "sm:relative sm:z-0",
          "sm:translate-x-0",
          isOpen ? "sm:w-80" : "sm:w-0 sm:overflow-hidden",
        )}
        aria-label="Conversation history sidebar"
      >
        {/* Header */}
        <div className="flex items-center justify-between px-4 py-3">
          <button
            onClick={onNew}
            className={cn(
              "flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium",
              "text-sidebar-foreground hover:text-sidebar-text hover:bg-sidebar-hover",
              "transition-all duration-150 active:scale-[0.97]",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              "cursor-pointer",
            )}
            aria-label="New conversation"
          >
            <Plus className="h-4 w-4" />
            New chat
          </button>
          <button
            onClick={onToggle}
            className={cn(
              "flex h-8 w-8 items-center justify-center rounded-lg",
              "text-sidebar-foreground hover:text-sidebar-text hover:bg-sidebar-hover",
              "transition-colors duration-150",
              "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
              "cursor-pointer sm:hidden",
            )}
            aria-label="Close sidebar"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Conversation list */}
        <nav className="flex-1 overflow-y-auto px-2 pb-2 h-full" aria-label="Conversations">
          {conversations.length === 0 ? (
            <div className="flex flex-col items-center justify-center px-4 py-16 text-center">
              <Sparkles className="mb-3 h-8 w-8 text-sidebar-foreground/30" />
              <p className="text-sm text-sidebar-foreground/50">
                No conversations yet
              </p>
              <button
                onClick={onNew}
                className="mt-3 text-sm text-primary hover:underline cursor-pointer"
              >
                Start a new one
              </button>
            </div>
          ) : (
            grouped.map((group) => (
              <div key={group.label} className="mb-1">
                <p className="px-3 py-1.5 text-[11px] font-medium uppercase tracking-wider text-sidebar-foreground/40">
                  {group.label}
                </p>
                {group.convs.map((conv) => (
                  <button
                    key={conv.id}
                    onClick={() => onSelect(conv.id)}
                    className={cn(
                      "group relative flex w-full items-start gap-3 rounded-lg px-3 py-2.5 text-left",
                      "transition-all duration-150",
                      "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                      "cursor-pointer",
                      conv.id === activeId
                        ? "bg-sidebar-active text-sidebar-text"
                        : "text-sidebar-foreground hover:bg-sidebar-hover hover:text-sidebar-text",
                    )}
                    aria-current={conv.id === activeId ? "page" : undefined}
                  >
                    <MessageSquare className="mt-0.5 h-4 w-4 shrink-0 opacity-60" />
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-medium">
                        {conv.title}
                      </p>
                      <p className="mt-0.5 text-[11px] text-sidebar-foreground/40">
                        {conv.messages.length} message
                        {conv.messages.length !== 1 ? "s" : ""}
                        {" · "}
                        {formatDate(conv.updatedAt)}
                      </p>
                    </div>
                    <span
                      onClick={(e) => handleDelete(e, conv.id)}
                      onKeyDown={(e) => {
                        if (e.key === "Enter" || e.key === " ") {
                          e.preventDefault();
                          e.stopPropagation();
                          onDelete(conv.id);
                        }
                      }}
                      className={cn(
                        "absolute right-2 top-[55%] -translate-y-1/2",
                        "flex h-7 w-7 items-center justify-center rounded-md",
                        "opacity-0 group-hover:opacity-100 group-focus-visible:opacity-100",
                        "text-sidebar-foreground hover:text-destructive hover:bg-destructive/10",
                        "transition-all duration-150",
                        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                        "focus-visible:opacity-100",
                        "cursor-pointer",
                      )}
                      role="button"
                      aria-label={`Delete conversation: ${conv.title}`}
                      title="Delete conversation"
                      tabIndex={0}
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </span>
                  </button>
                ))}
              </div>
            ))
          )}
        </nav>

        {/* Footer */}
        <div className="border-t border-sidebar-hover px-3 py-2 space-y-1">
          {onOpenSettings && (
            <button
              onClick={onOpenSettings}
              className={cn(
                "flex w-full items-center gap-2 rounded-lg px-3 py-2",
                "text-sm text-sidebar-foreground hover:text-sidebar-text hover:bg-sidebar-hover",
                "transition-colors duration-150",
                "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                "cursor-pointer",
              )}
            >
              <Settings className="h-4 w-4 text-primary" />
              API Settings
            </button>
          )}
          {conversations.length > 0 && (
            <button
              onClick={onClear}
              className={cn(
                "flex w-full items-center gap-2 rounded-lg px-3 py-2",
                "text-sm text-sidebar-foreground hover:text-destructive hover:bg-destructive/10",
                "transition-colors duration-150",
                "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                "cursor-pointer",
              )}
            >
              <Trash2 className="h-4 w-4" />
              Clear conversations
            </button>
          )}
        </div>

        {/* Bottom branding */}
        <div className="border-t border-sidebar-hover px-4 py-3">
          <p className="text-xs text-sidebar-foreground/30">
            Simple AI Agent
          </p>
        </div>

      </aside>

      {/* Toggle button (desktop) */}
      <button
        onClick={onToggle}
        className={cn(
          "absolute left-0 top-1/2 z-50 -translate-y-1/2",
          "hidden sm:flex h-9 w-6 items-center justify-center",
          "rounded-r-lg border border-l-0 border-border bg-sidebar",
          "text-sidebar-foreground hover:text-sidebar-text",
          "transition-colors duration-150",
          "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
          "cursor-pointer",
          isOpen && "sm:left-80",
        )}
        style={{ transitionProperty: "left, color, background-color" }}
        aria-label={isOpen ? "Close sidebar" : "Open sidebar"}
      >
        {isOpen ? (
          <ChevronLeft className="h-3.5 w-3.5" />
        ) : (
          <ChevronRight className="h-3.5 w-3.5" />
        )}
      </button>
    </>
  );
}