"use client";

import { FormEvent, useState } from "react";

type ChatComposerProps = {
  isStreaming: boolean;
  onSubmit: (value: string) => Promise<void>;
};

export function ChatComposer({ isStreaming, onSubmit }: ChatComposerProps) {
  const [value, setValue] = useState("");

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = value.trim();
    if (!trimmed || isStreaming) {
      return;
    }
    setValue("");
    await onSubmit(trimmed);
  }

  return (
    <form className="flex flex-col gap-3 sm:flex-row" onSubmit={handleSubmit}>
      <textarea
        className="min-h-24 flex-1 resize-none rounded-3xl border border-black/10 bg-sand px-5 py-4 text-base text-ink outline-none transition focus:border-clay"
        placeholder="Ask the knowledge base a question..."
        value={value}
        onChange={(event) => setValue(event.target.value)}
        disabled={isStreaming}
      />
      <button
        type="submit"
        disabled={isStreaming || value.trim().length === 0}
        className="rounded-3xl bg-forest px-6 py-4 text-sm font-medium text-white transition hover:bg-[#1a3028] disabled:cursor-not-allowed disabled:bg-black/20"
      >
        {isStreaming ? "Streaming..." : "Send"}
      </button>
    </form>
  );
}
