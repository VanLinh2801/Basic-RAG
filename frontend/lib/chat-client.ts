import type {
  ChatDoneEvent,
  ChatPayload,
  ChatTransportHandlers,
  TransportMode,
} from "@/lib/types";

type WebSocketServerEvent =
  | { type: "ack" }
  | { type: "token"; token: string }
  | ({ type: "done" } & ChatDoneEvent)
  | { type: "error"; message: string };

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
const WS_URL = process.env.NEXT_PUBLIC_WS_URL ?? "ws://localhost:8000/ws/chat";

export function createChatTransportClient() {
  let socket: WebSocket | null = null;

  async function ensureSocket(): Promise<TransportMode> {
    if (typeof window === "undefined") {
      return "sse";
    }
    if (socket && socket.readyState === WebSocket.OPEN) {
      return "ws";
    }

    return new Promise<TransportMode>((resolve, reject) => {
      const nextSocket = new WebSocket(WS_URL);
      nextSocket.onopen = () => {
        socket = nextSocket;
        resolve("ws");
      };
      nextSocket.onerror = () => {
        nextSocket.close();
        reject(new Error("WebSocket connection failed."));
      };
    });
  }

  async function sendMessage(payload: ChatPayload, handlers: ChatTransportHandlers): Promise<TransportMode> {
    try {
      await ensureSocket();
      if (!socket) {
        throw new Error("WebSocket connection failed.");
      }
      handlers.onConnectionChange("connected", "ws");
      await sendViaWebSocket(socket, payload, handlers);
      return "ws";
    } catch {
      handlers.onConnectionChange("fallback", "sse");
      await sendViaSse(payload, handlers);
      return "sse";
    }
  }

  return {
    ensureSocket,
    sendMessage,
  };
}

async function sendViaWebSocket(socket: WebSocket, payload: ChatPayload, handlers: ChatTransportHandlers): Promise<void> {
  return new Promise<void>((resolve, reject) => {
    const handleMessage = (event: MessageEvent<string>) => {
      const data = JSON.parse(event.data) as WebSocketServerEvent;
      if (data.type === "token") {
        handlers.onToken(data.token);
        return;
      }
      if (data.type === "done") {
        cleanup();
        handlers.onDone(data);
        resolve();
        return;
      }
      if (data.type === "error") {
        cleanup();
        handlers.onError(data.message);
        reject(new Error(data.message));
      }
    };

    const handleClose = () => {
      cleanup();
      handlers.onConnectionChange("disconnected", "ws");
      reject(new Error("WebSocket connection closed."));
    };

    const cleanup = () => {
      socket.removeEventListener("message", handleMessage);
      socket.removeEventListener("close", handleClose);
    };

    socket.addEventListener("message", handleMessage);
    socket.addEventListener("close", handleClose, { once: true });
    socket.send(
      JSON.stringify({
        type: "chat",
        ...payload,
      }),
    );
  });
}

async function sendViaSse(payload: ChatPayload, handlers: ChatTransportHandlers): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      ...payload,
      stream: true,
    }),
  });

  if (!response.ok || !response.body) {
    const detail = await response.text();
    handlers.onError(detail || "Streaming request failed.");
    throw new Error(detail || "Streaming request failed.");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) {
      break;
    }
    buffer += decoder.decode(value, { stream: true });
    const frames = buffer.split("\n\n");
    buffer = frames.pop() ?? "";

    for (const frame of frames) {
      const event = parseSseFrame(frame);
      if (!event) {
        continue;
      }
      if (event.type === "token") {
        handlers.onToken(String((event.data as { token: string }).token ?? ""));
      } else if (event.type === "done") {
        handlers.onDone(event.data as ChatDoneEvent);
      } else if (event.type === "error") {
        const message = String((event.data as { message: string }).message ?? "Streaming request failed.");
        handlers.onError(message);
        throw new Error(message);
      }
    }
  }
}

function parseSseFrame(frame: string): { type: string; data: unknown } | null {
  const lines = frame.split("\n");
  const eventLine = lines.find((line) => line.startsWith("event: "));
  const dataLine = lines.find((line) => line.startsWith("data: "));
  if (!eventLine || !dataLine) {
    return null;
  }
  return {
    type: eventLine.replace("event: ", "").trim(),
    data: JSON.parse(dataLine.replace("data: ", "").trim()),
  };
}
