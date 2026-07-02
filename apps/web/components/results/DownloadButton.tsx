"use client";

import { downloadTextFile } from "@/lib/download";

interface DownloadButtonProps {
  content: string | undefined | null;
  originalFilename: string;
  extension: string;
  mime: string;
  label: string;
}

export function DownloadButton({
  content,
  originalFilename,
  extension,
  mime,
  label,
}: DownloadButtonProps) {
  const disabled = !content;

  return (
    <button
      type="button"
      disabled={disabled}
      onClick={() => {
        if (content) downloadTextFile(content, originalFilename, extension, mime);
      }}
      className={`rounded-lg border px-4 py-2 text-sm font-medium transition-colors ${
        disabled
          ? "cursor-not-allowed border-white/10 text-gray-500"
          : "border-blue-500/40 text-blue-300 hover:bg-blue-500/10"
      }`}
    >
      {label}
    </button>
  );
}
