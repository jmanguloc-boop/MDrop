"use client";

import { useState } from "react";

interface CopyButtonProps {
  markdown: string | undefined | null;
}

type CopyStatus = "idle" | "copied" | "error";

export function CopyButton({ markdown }: CopyButtonProps) {
  const [status, setStatus] = useState<CopyStatus>("idle");
  const disabled = !markdown;

  const handleClick = async () => {
    if (!markdown) return;
    try {
      await navigator.clipboard.writeText(markdown);
      setStatus("copied");
    } catch {
      setStatus("error");
    } finally {
      setTimeout(() => setStatus("idle"), 2000);
    }
  };

  return (
    <div className="inline-flex items-center gap-2">
      <button
        type="button"
        disabled={disabled}
        onClick={handleClick}
        className={`rounded-lg border px-4 py-2 text-sm font-medium transition-colors ${
          disabled
            ? "cursor-not-allowed border-white/10 text-gray-500"
            : "border-blue-500/40 text-blue-300 hover:bg-blue-500/10"
        }`}
      >
        Copy Markdown
      </button>
      {status === "copied" && (
        <span className="text-sm text-green-400" role="status">
          Copied!
        </span>
      )}
      {status === "error" && (
        <span className="text-sm text-red-400" role="alert">
          Could not copy — try again.
        </span>
      )}
    </div>
  );
}
