import { SourceList } from "@/components/source-list";
import type { ChatMessageViewModel } from "@/lib/types";

type MessageBubbleProps = {
  message: ChatMessageViewModel;
};

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <article className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={[
          "max-w-[85%] rounded-[1.75rem] px-5 py-4",
          isUser ? "bg-forest text-white" : "border border-black/8 bg-sand text-ink",
        ].join(" ")}
      >
        <div className="mb-2 flex items-center gap-2 text-xs uppercase tracking-[0.22em] opacity-60">
          <span>{message.role}</span>
          {!isUser ? <span>{message.status}</span> : null}
        </div>
        <p className="whitespace-pre-wrap text-sm leading-7">{message.content || (message.status === "streaming" ? "..." : "")}</p>
        {!isUser && message.sources.length > 0 ? <SourceList sources={message.sources} grounded={message.grounded} /> : null}
      </div>
    </article>
  );
}
