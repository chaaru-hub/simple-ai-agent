export default function TypingIndicator() {
  return (
    <div
      className="flex h-7 items-center gap-1 px-1"
      role="status"
      aria-label="AI is typing"
    >
      <span className="typing-dot h-1.5 w-1.5 rounded-full bg-primary" />
      <span className="typing-dot h-1.5 w-1.5 rounded-full bg-primary" />
      <span className="typing-dot h-1.5 w-1.5 rounded-full bg-primary" />
    </div>
  );
}
