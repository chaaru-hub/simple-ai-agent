/**
 * Model configuration for the AI Agent.
 * 
 * Each model has an id, display name, provider (routes to the right backend),
 * and the actual model string sent to the API.
 */
export interface ModelOption {
  id: string;
  name: string;
  provider: "groq" | "claude";
  model: string;
}

export const MODELS: ModelOption[] = [
  {
    id: "groq-llama",
    name: "Groq — Llama 3.3 70B",
    provider: "groq",
    model: "llama-3.3-70b-versatile",
  },
  {
    id: "claude-sonnet",
    name: "Claude — Sonnet 4",
    provider: "claude",
    model: "claude-sonnet-4-20250514",
  },
  {
    id: "claude-haiku",
    name: "Claude — Haiku 3.5",
    provider: "claude",
    model: "claude-3-5-haiku-20241022",
  },
  {
    id: "claude-opus",
    name: "Claude — Opus 4",
    provider: "claude",
    model: "claude-opus-4-20250514",
  },
];

export const DEFAULT_MODEL_ID = "groq-llama";