"use client";

import { useState } from "react";

import type { SourceItem } from "@/lib/types";

type SourceListProps = {
  sources: SourceItem[];
  grounded: boolean;
};

export function SourceList({ sources, grounded }: SourceListProps) {
  const [open, setOpen] = useState(false);

  return (
    <div className="mt-4 rounded-2xl border border-black/8 bg-white/70 p-3">
      <button
        type="button"
        onClick={() => setOpen((current) => !current)}
        className="flex w-full items-center justify-between text-left text-xs uppercase tracking-[0.2em] text-black/60"
      >
        <span>{grounded ? "Retrieved Sources" : "Ungrounded Response"}</span>
        <span>{open ? "Hide" : "Show"}</span>
      </button>
      {open ? (
        <div className="mt-3 space-y-3">
          {sources.map((source, index) => (
            <div key={`${source.document_id}-${source.chunk_index}-${index}`} className="rounded-2xl bg-sand px-3 py-3 text-sm">
              <div className="mb-1 flex items-center justify-between gap-4 text-xs uppercase tracking-[0.2em] text-black/50">
                <span>{source.source}</span>
                <span>score {source.score.toFixed(3)}</span>
              </div>
              <p className="text-black/75">{source.snippet}</p>
            </div>
          ))}
        </div>
      ) : null}
    </div>
  );
}
