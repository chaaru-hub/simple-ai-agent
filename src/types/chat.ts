export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  image?: string; // base64 data URL for attached images
  fileName?: string; // original file name for attached files
  timestamp: number;
}

export interface Conversation {
  id: string;
  title: string;
  messages: Message[];
  createdAt: number;
  updatedAt: number;
  modelId?: string; // which model was used for this conversation
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  image?: string; // base64 data URL for user-attached images
}

export interface ChatRequest {
  message: string;
  messages?: ChatMessage[];
  image?: string; // base64 data URL of attached image
  model?: string; // selected model ID
}

export interface ChatResponse {
  response: string;
  conversation_id: number;
}

export interface ApiError {
  error: string;
  detail?: string;
}