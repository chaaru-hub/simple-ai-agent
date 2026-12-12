import { Code2, Calculator, BookOpen, ImageIcon, type LucideIcon } from "lucide-react";
import { cn } from "../utils/cn";

export type StarterKind = "code" | "math" | "learn" | "image";

interface Starter {
  kind: StarterKind;
  title: string;
  description: string;
  prompt: string;
  icon: LucideIcon;
  tone: string;
}

const STARTERS: Starter[] = [
  {
    kind: "code",
    title: "Code",
    description: "Debug an error or write a function",
    prompt: "Write a function that ",
    icon: Code2,
    tone: "bg-blue-500/12 text-blue-600 dark:text-blue-400",
  },
  {
    kind: "math",
    title: "Math",
    description: "Step-by-step solutions you can follow",
    prompt: "Solve step by step: ",
    icon: Calculator,
    tone: "bg-amber-500/14 text-amber-600 dark:text-amber-400",
  },
  {
    kind: "learn",
    title: "Learn",
    description: "Explain a new idea in terms you know",
    prompt: "Explain like I'm new to it: ",
    icon: BookOpen,
    tone: "bg-emerald-500/12 text-emerald-600 dark:text-emerald-400",
  },
  {
    kind: "image",
    title: "Image",
    description: "Upload a photo and ask about it",
    prompt: "What's in this image?",
    icon: ImageIcon,
    tone: "bg-violet-500/12 text-violet-600 dark:text-violet-400",
  },
];

interface WelcomeProps {
  name?: string;
  onPick: (kind: StarterKind, prompt: string) => void;
}

export default function Welcome({ name, onPick }: WelcomeProps) {
  return (
    <div className="rise-in w-full">
      <h1 className="text-2xl font-extrabold tracking-tight text-foreground sm:text-[28px]">
        Hi {name ? name : "there"}. Pick a starting point.
      </h1>
      <p className="mt-1.5 text-sm text-muted-foreground">
        Choose a task below, or just type your question.
      </p>

      <div className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
        {STARTERS.map((s) => {
          const Icon = s.icon;
          return (
            <button
              key={s.kind}
              onClick={() => onPick(s.kind, s.prompt)}
              className={cn(
                "group flex flex-col items-start rounded-xl border border-border bg-surface p-3.5 text-left",
                "shadow-sm shadow-black/[0.03]",
                "transition-all duration-150 hover:-translate-y-0.5 hover:border-primary/40 hover:shadow-md",
                "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
                "cursor-pointer",
              )}
            >
              <span className={cn("flex h-8 w-8 items-center justify-center rounded-lg", s.tone)}>
                <Icon className="h-4 w-4" />
              </span>
              <span className="mt-3 text-sm font-bold text-foreground">{s.title}</span>
              <span className="mt-1 text-xs leading-snug text-muted-foreground">
                {s.description}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
