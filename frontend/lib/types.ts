export type ChatRole = "user" | "assistant";
export type MessageStatus = "streaming" | "done" | "error";
export type ConnectionStatus = "idle" | "connected" | "fallback" | "disconnected";
export type TransportMode = "ws" | "sse";

export type ChatHistoryMessage = {
  role: ChatRole;
  content: string;
};

export type SourceItem = {
  source: string;
  chunk_index: number;
  score: number;
  document_id: string;
  page?: number | null;
  snippet: string;
  metadata: Record<string, unknown>;
};

export type ChatMessageViewModel = {
  id: string;
  role: ChatRole;
  content: string;
  sources: SourceItem[];
  grounded: boolean;
  status: MessageStatus;
};

export type ChatPayload = {
  message: string;
  history: ChatHistoryMessage[];
  top_k?: number;
  score_threshold?: number;
};

export type ChatDoneEvent = {
  sources: SourceItem[];
  retrieval: Array<Record<string, unknown>>;
  grounded: boolean;
  usage: Record<string, unknown> | null;
};

export type ChatTransportHandlers = {
  onConnectionChange: (status: ConnectionStatus, transport: TransportMode) => void;
  onToken: (token: string) => void;
  onDone: (event: ChatDoneEvent) => void;
  onError: (message: string) => void;
};
