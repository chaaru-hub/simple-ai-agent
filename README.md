# Simple AI Agent

A full-stack AI assistant with a React frontend and a Python/FastAPI backend that uses the Hugging Face Inference API for intelligent responses.

## Architecture

```
app/                    # Python backend
├── __init__.py         # Package marker
├── main.py             # Legacy CLI entry point
├── api.py              # FastAPI server (served at /api)
├── classifier.py       # Intent classification & LLM orchestration
├── llm.py              # Hugging Face Inference API integration
├── prompts.py          # System prompt templates
├── reader.py           # Input validation
├── writer.py           # Response formatting
src/                    # React frontend
├── App.tsx             # Root component
├── main.tsx            # Vite entry point
├── index.css           # Tailwind styles & design tokens
├── api/chat.ts         # Backend API client
├── hooks/useChat.ts    # Chat state management
├── types/chat.ts       # TypeScript types
└── components/         # UI components
    ├── ChatLayout.tsx
    ├── ChatArea.tsx
    ├── ChatInput.tsx
    ├── Sidebar.tsx
    ├── MessageBubble.tsx
    ├── TypingIndicator.tsx
    └── ThemeToggle.tsx
```

## Environment Variables

VariableRequiredDescription`HUGGINGFACE_TOKEN`NoA free Hugging Face token for higher API rate limits. Get yours at [hf.co/settings/tokens](https://hf.co/settings/tokens). Without it, the app still works but is subject to anonymous rate limiting.

**Where to set it in production:** Add `HUGGINGFACE_TOKEN` to your deployment environment (e.g. Vercel Environment Variables, Railway Secrets, Docker `-e` flag).

**Where to set it locally:** The `.env` file at the project root — the dev server loads it automatically.

## Quick Start

```bash
# Install frontend dependencies
npm install

# Install backend dependencies
pip install -r requirements.txt

# (Optional) Set a Hugging Face token for higher rate limits
# export HUGGINGFACE_TOKEN=hf_your_token_here

# Start both frontend and backend
npm run dev
```

The frontend runs on `http://localhost:5173` and proxies API requests to the backend at `http://localhost:8765`.

## API Endpoints

### `POST /api/chat`

Send a message to the AI assistant.

**Request body:**

```json
{
  "message": "What is the capital of France?",
  "messages": [
    { "role": "user", "content": "Hi there!" },
    { "role": "assistant", "content": "Hello! How can I help you?" }
  ]
}
```

**Response:**

```json
{
  "response": "The capital of France is Paris."
}
```

### `GET /api/health`

Health check endpoint. Returns `{ "status": "ok" }` when the server is running.

## How It Works

1. The frontend sends the user's message and conversation history to `POST /api/chat`.
2. The Python backend classifies the user's intent (general knowledge, code, explanation, etc.).
3. It builds a prompt using the Zephyr 7B chat template and calls the Hugging Face Inference API.
4. If the API is unavailable (cold start, rate limit), it falls back to a small set of hardcoded responses.
5. The generated response is returned to the frontend and displayed in the chat UI.

## Fallback Responses

If the Hugging Face API is unavailable (cold start on free tier or rate-limited), the assistant falls back to these canned responses:

- **Greeting:** Responds to "hello", "hi", etc.
- **General knowledge:** Returns encyclopedia-style entries for common topics (France, moon landing, etc.)
- **Code:** Provides code snippets for common tasks
- **Explanations:** Explains technical concepts like recursion, APIs, and Docker
- **Fallback:** Returns a polite "I'm not sure how to answer that" message
