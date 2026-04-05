import { MessageBubble } from "@/components/message-bubble";
import type { ChatMessageViewModel } from "@/lib/types";

type MessageListProps = {
  messages: ChatMessageViewModel[];
};

export function MessageList({ messages }: MessageListProps) {
  return (
    <section className="flex h-full flex-col gap-4 overflow-y-auto px-6 py-6">
      {messages.length === 0 ? (
        <div className="flex flex-1 items-center justify-center rounded-[1.5rem] border border-dashed border-black/10 bg-white/40 p-10 text-center text-black/45">
          Start a conversation. Responses will stream in real time and attach retrieved sources when available.
        </div>
      ) : (
        messages.map((message) => <MessageBubble key={message.id} message={message} />)
      )}
    </section>
  );
}
