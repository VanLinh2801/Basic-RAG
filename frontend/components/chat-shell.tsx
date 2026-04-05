"use client";

import { useEffect, useRef, useState } from "react";

import { ChatComposer } from "@/components/chat-composer";
import { MessageList } from "@/components/message-list";
import { createChatTransportClient } from "@/lib/chat-client";
import type { ChatHistoryMessage, ChatMessageViewModel, ConnectionStatus, TransportMode } from "@/lib/types";

function createMessage(role: "user" | "assistant", content: string): ChatMessageViewModel {
  return {
    id: crypto.randomUUID(),
    role,
    content,
    sources: [],
    grounded: false,
    status: role === "assistant" ? "streaming" : "done",
  };
}

export function ChatShell() {
  const clientRef = useRef(createChatTransportClient());
  const [messages, setMessages] = useState<ChatMessageViewModel[]>([]);
  const [connectionStatus, setConnectionStatus] = useState<ConnectionStatus>("idle");
  const [transportMode, setTransportMode] = useState<TransportMode>("ws");
  const [isStreaming, setIsStreaming] = useState(false);
  const [lastError, setLastError] = useState<string | null>(null);

  useEffect(() => {
    void clientRef.current.ensureSocket().then((mode) => {
      setTransportMode(mode);
      setConnectionStatus(mode === "ws" ? "connected" : "fallback");
    }).catch(() => {
      setTransportMode("sse");
      setConnectionStatus("fallback");
    });
  }, []);

  async function handleSubmit(input: string) {
    if (!input.trim() || isStreaming) {
      return;
    }

    const userMessage = createMessage("user", input.trim());
    const assistantMessage = createMessage("assistant", "");
    setMessages((current) => [...current, userMessage, assistantMessage]);
    setIsStreaming(true);
    setLastError(null);

    const history = buildHistory([...messages, userMessage]);
    let activeTransport: TransportMode = transportMode;

    try {
      const mode = await clientRef.current.sendMessage(
        {
          message: input.trim(),
          history,
        },
        {
          onConnectionChange: (status, transport) => {
            activeTransport = transport;
            setConnectionStatus(status);
            setTransportMode(transport);
          },
          onToken: (token) => {
            setMessages((current) =>
              current.map((item) =>
                item.id === assistantMessage.id
                  ? { ...item, content: item.content + token, status: "streaming" }
                  : item,
              ),
            );
          },
          onDone: (done) => {
            setMessages((current) =>
              current.map((item) =>
                item.id === assistantMessage.id
                  ? {
                      ...item,
                      sources: done.sources,
                      grounded: done.grounded,
                      status: "done",
                    }
                  : item,
              ),
            );
            setConnectionStatus(activeTransport === "ws" ? "connected" : "fallback");
          },
          onError: (message) => {
            setLastError(message);
            setMessages((current) =>
              current.map((item) =>
                item.id === assistantMessage.id
                  ? {
                      ...item,
                      content: item.content || "The assistant could not complete this response.",
                      status: "error",
                    }
                  : item,
              ),
            );
          },
        },
      );
      setTransportMode(mode);
    } catch (error) {
      const message = error instanceof Error ? error.message : "Chat request failed.";
      setLastError(message);
      setMessages((current) =>
        current.map((item) =>
          item.id === assistantMessage.id
            ? { ...item, content: "The assistant could not complete this response.", status: "error" }
            : item,
        ),
      );
    } finally {
      setIsStreaming(false);
    }
  }

  return (
    <main className="min-h-screen px-4 py-6 sm:px-6 lg:px-8">
      <div className="mx-auto flex min-h-[calc(100vh-3rem)] max-w-5xl flex-col rounded-[2rem] border border-black/5 bg-white/80 shadow-soft backdrop-blur">
        <header className="flex items-center justify-between border-b border-black/5 px-6 py-5">
          <div>
            <p className="text-xs uppercase tracking-[0.3em] text-black/45">Basic RAG</p>
            <h1 className="mt-1 text-2xl font-semibold text-ink">Realtime Retrieval Chat</h1>
          </div>
          <div className="rounded-full border border-black/10 bg-sand px-4 py-2 text-sm text-black/65">
            <span className="font-medium text-ink">{connectionStatus}</span>
            <span className="mx-2 text-black/30">/</span>
            <span>{transportMode}</span>
          </div>
        </header>

        <div className="flex-1 overflow-hidden">
          <MessageList messages={messages} />
        </div>

        <div className="border-t border-black/5 px-6 py-5">
          {lastError ? <p className="mb-3 text-sm text-red-700">{lastError}</p> : null}
          <ChatComposer isStreaming={isStreaming} onSubmit={handleSubmit} />
        </div>
      </div>
    </main>
  );
}

function buildHistory(messages: ChatMessageViewModel[]): ChatHistoryMessage[] {
  return messages
    .filter((message) => message.content.trim().length > 0)
    .slice(-8)
    .map((message) => ({
      role: message.role,
      content: message.content,
    }));
}
