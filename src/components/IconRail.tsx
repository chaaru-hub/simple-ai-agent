import type { ReactNode } from "react";
import { Sparkles, Plus, MessagesSquare, Search, Settings, Sun, Moon, LogOut } from "lucide-react";
import { cn } from "../utils/cn";

interface IconRailProps {
  panelOpen: boolean;
  theme: "dark" | "light";
  onNewChat: () => void;
  onToggleChats: () => void;
  onSearch: () => void;
  onOpenSettings: () => void;
  onToggleTheme: () => void;
  onSignOut: () => void;
  userLabel: string;
}

function RailButton({
  label,
  onClick,
  active,
  children,
}: {
  label: string;
  onClick: () => void;
  active?: boolean;
  children: ReactNode;
}) {
  return (
    <button
      onClick={onClick}
      title={label}
      aria-label={label}
      aria-pressed={active}
      className={cn(
        "group relative flex h-9 w-9 items-center justify-center rounded-lg",
        "transition-colors duration-150",
        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
        "cursor-pointer",
        active
          ? "bg-sidebar-active text-primary"
          : "text-sidebar-foreground hover:bg-sidebar-hover hover:text-sidebar-text",
      )}
    >
      {children}
    </button>
  );
}

export default function IconRail({
  panelOpen,
  theme,
  onNewChat,
  onToggleChats,
  onSearch,
  onOpenSettings,
  onToggleTheme,
  onSignOut,
  userLabel,
}: IconRailProps) {
  return (
    <nav
      className="relative z-50 flex h-full w-14 shrink-0 flex-col items-center border-r border-border bg-rail py-3"
      aria-label="Main navigation"
    >
      <div
        className="mb-4 flex h-9 w-9 items-center justify-center rounded-xl bg-primary text-on-primary shadow-md shadow-primary/25"
        title="Simple AI Agent"
      >
        <Sparkles className="h-4 w-4" />
      </div>

      <div className="flex flex-col items-center gap-1.5">
        <button
          onClick={onNewChat}
          title="New chat"
          aria-label="New chat"
          className={cn(
            "flex h-9 w-9 items-center justify-center rounded-lg",
            "bg-primary/12 text-primary hover:bg-primary/20",
            "transition-colors duration-150",
            "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
            "cursor-pointer",
          )}
        >
          <Plus className="h-4 w-4" />
        </button>
        <RailButton label="Your chats" onClick={onToggleChats} active={panelOpen}>
          <MessagesSquare className="h-4 w-4" />
        </RailButton>
        <RailButton label="Search chats" onClick={onSearch}>
          <Search className="h-4 w-4" />
        </RailButton>
      </div>

      <div className="mt-auto flex flex-col items-center gap-1.5">
        <RailButton label="API settings" onClick={onOpenSettings}>
          <Settings className="h-4 w-4" />
        </RailButton>
        <RailButton
          label={theme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
          onClick={onToggleTheme}
        >
          {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
        </RailButton>
        <RailButton label={`Sign out (${userLabel})`} onClick={onSignOut}>
          <LogOut className="h-4 w-4" />
        </RailButton>
      </div>
    </nav>
  );
}
