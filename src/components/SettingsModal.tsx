import { useState, useEffect } from "react";
import { X, Key, Check, ExternalLink, Eye, EyeOff, Loader2, ShieldCheck, AlertCircle } from "lucide-react";
import { cn } from "../utils/cn";
import { fetchSettings, saveSettings, type SettingsInfo } from "../api/chat";

interface SettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export default function SettingsModal({ isOpen, onClose }: SettingsModalProps) {
  const [settings, setSettings] = useState<SettingsInfo | null>(null);
  const [groqKey, setGroqKey] = useState("");
  const [anthropicKey, setAnthropicKey] = useState("");
  const [showGroqKey, setShowGroqKey] = useState(false);
  const [showAnthropicKey, setShowAnthropicKey] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    if (!isOpen) return;
    setIsLoading(true);
    setSuccessMessage(null);
    setErrorMessage(null);
    fetchSettings()
      .then((data) => {
        setSettings(data);
      })
      .catch((err) => {
        setErrorMessage("Failed to load settings: " + (err instanceof Error ? err.message : String(err)));
      })
      .finally(() => setIsLoading(false));
  }, [isOpen]);

  if (!isOpen) return null;

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    setSuccessMessage(null);
    setErrorMessage(null);

    try {
      const updated = await saveSettings(
        groqKey.trim() || undefined,
        anthropicKey.trim() || undefined
      );
      setSettings(updated);
      setGroqKey("");
      setAnthropicKey("");
      setSuccessMessage("API Key saved successfully! The backend LLM client has been reinitialized.");
      setTimeout(() => {
        setSuccessMessage(null);
      }, 3000);
    } catch (err) {
      setErrorMessage("Failed to save settings: " + (err instanceof Error ? err.message : String(err)));
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in duration-200">
      <div
        className={cn(
          "relative w-full max-w-md rounded-2xl border border-border/80 bg-surface p-6 shadow-2xl",
          "animate-in zoom-in-95 duration-200"
        )}
      >
        {/* Header */}
        <div className="flex items-center justify-between border-b border-border/40 pb-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary/10 text-primary">
              <Key className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-semibold text-foreground">API Settings</h2>
              <p className="text-xs text-muted-foreground">Manage your AI provider credentials</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="flex h-8 w-8 items-center justify-center rounded-lg text-muted-foreground hover:bg-muted hover:text-foreground transition-colors cursor-pointer"
            aria-label="Close settings"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Form Content */}
        {isLoading ? (
          <div className="flex flex-col items-center justify-center py-12 text-muted-foreground">
            <Loader2 className="h-6 w-6 animate-spin mb-2" />
            <p className="text-xs">Loading API key settings...</p>
          </div>
        ) : (
          <form onSubmit={handleSave} className="mt-4 space-y-4">
            {successMessage && (
              <div className="flex items-center gap-2 rounded-xl bg-emerald-500/10 border border-emerald-500/30 px-3.5 py-2.5 text-xs text-emerald-600 dark:text-emerald-400">
                <ShieldCheck className="h-4 w-4 shrink-0" />
                <span>{successMessage}</span>
              </div>
            )}

            {errorMessage && (
              <div className="flex items-center gap-2 rounded-xl bg-destructive/10 border border-destructive/30 px-3.5 py-2.5 text-xs text-destructive">
                <AlertCircle className="h-4 w-4 shrink-0" />
                <span>{errorMessage}</span>
              </div>
            )}

            {/* Groq Key Section */}
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label className="text-xs font-medium text-foreground">
                  Groq API Key <span className="text-destructive">*</span>
                </label>
                <a
                  href="https://console.groq.com/keys"
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center gap-1 text-[11px] font-medium text-primary hover:underline"
                >
                  Get free key <ExternalLink className="h-3 w-3" />
                </a>
              </div>
              <div className="relative">
                <input
                  type={showGroqKey ? "text" : "password"}
                  value={groqKey}
                  onChange={(e) => setGroqKey(e.target.value)}
                  placeholder={
                    settings?.groq_key_configured
                      ? `Active (${settings.groq_key_masked}) — enter new to replace`
                      : "gsk_..."
                  }
                  className="w-full rounded-xl border border-border/80 bg-background px-3.5 py-2 pr-10 text-xs text-foreground placeholder:text-muted-foreground/50 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
                />
                <button
                  type="button"
                  onClick={() => setShowGroqKey(!showGroqKey)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground/60 hover:text-foreground"
                >
                  {showGroqKey ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                </button>
              </div>
              <p className="text-[11px] text-muted-foreground/70">
                Powers Llama 3.3 70B, Vision, & Mixtral models. Status:{" "}
                {settings?.groq_key_configured ? (
                  <span className="font-semibold text-emerald-500">Configured ({settings.groq_key_masked})</span>
                ) : (
                  <span className="font-semibold text-amber-500">Not Configured / Invalid</span>
                )}
              </p>
            </div>

            {/* Anthropic Key Section */}
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label className="text-xs font-medium text-foreground">
                  Anthropic API Key <span className="text-muted-foreground/60">(Optional)</span>
                </label>
                <a
                  href="https://console.anthropic.com/keys"
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center gap-1 text-[11px] font-medium text-primary hover:underline"
                >
                  Get key <ExternalLink className="h-3 w-3" />
                </a>
              </div>
              <div className="relative">
                <input
                  type={showAnthropicKey ? "text" : "password"}
                  value={anthropicKey}
                  onChange={(e) => setAnthropicKey(e.target.value)}
                  placeholder={
                    settings?.anthropic_key_configured
                      ? `Active (${settings.anthropic_key_masked}) — enter new to replace`
                      : "sk-ant-..."
                  }
                  className="w-full rounded-xl border border-border/80 bg-background px-3.5 py-2 pr-10 text-xs text-foreground placeholder:text-muted-foreground/50 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
                />
                <button
                  type="button"
                  onClick={() => setShowAnthropicKey(!showAnthropicKey)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground/60 hover:text-foreground"
                >
                  {showAnthropicKey ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                </button>
              </div>
              <p className="text-[11px] text-muted-foreground/70">
                Powers Claude 3.5 Sonnet & Haiku models.
              </p>
            </div>

            {/* Footer Buttons */}
            <div className="flex items-center justify-end gap-2 border-t border-border/40 pt-4">
              <button
                type="button"
                onClick={onClose}
                className="rounded-xl border border-border px-4 py-2 text-xs font-medium text-foreground hover:bg-muted transition-colors cursor-pointer"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={isSaving || (!groqKey.trim() && !anthropicKey.trim())}
                className={cn(
                  "flex items-center gap-1.5 rounded-xl bg-primary px-4 py-2 text-xs font-medium text-on-primary shadow-sm hover:opacity-90 transition-all cursor-pointer",
                  "disabled:opacity-50 disabled:cursor-not-allowed"
                )}
              >
                {isSaving ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Check className="h-3.5 w-3.5" />}
                Save Settings
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
}
