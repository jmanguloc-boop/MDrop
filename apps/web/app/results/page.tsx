"use client";

import Link from "next/link";

import { CopyButton } from "@/components/results/CopyButton";
import { DownloadButton } from "@/components/results/DownloadButton";
import { MetricCards } from "@/components/results/MetricCards";
import { useSessionStore } from "@/store/session.store";

export default function ResultsPage() {
  const document = useSessionStore((s) => s.document);
  const result = useSessionStore((s) => s.result);

  if (!document || !result) {
    return (
      <div className="flex min-h-[70vh] items-center justify-center px-6">
        <div className="text-center">
          <p className="mb-4 text-gray-400">No results yet — upload a document first.</p>
          <Link href="/" className="text-blue-400 underline underline-offset-4 hover:text-blue-300">
            Go to upload
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-4xl px-6 py-10">
      <div className="mb-6 rounded-2xl border border-white/10 bg-white/[0.03] p-8 backdrop-blur-xl">
        <h1 className="mb-1 break-all text-2xl font-bold text-white">{document.filename}</h1>
        <p className="mb-6 text-sm text-gray-500">{document.format.toUpperCase()}</p>
        <MetricCards metrics={result.metrics} />
      </div>

      <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-8 backdrop-blur-xl">
        <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <h2 className="text-lg font-semibold text-white">Markdown preview</h2>
          <div className="flex flex-wrap items-center gap-3">
            <CopyButton markdown={result.markdown} />
            <DownloadButton
              content={result.markdown}
              originalFilename={document.filename}
              extension="md"
              mime="text/markdown"
              label="Download .md"
            />
            <DownloadButton
              content={result.markdown}
              originalFilename={document.filename}
              extension="txt"
              mime="text/plain"
              label="Download .txt"
            />
          </div>
        </div>
        <pre className="max-h-[480px] overflow-auto whitespace-pre-wrap rounded-xl border border-white/5 bg-black/30 p-4 text-sm text-gray-300">
          {result.markdown}
        </pre>
      </div>

      <div className="mt-6">
        <Link href="/" className="text-blue-400 underline underline-offset-4 hover:text-blue-300">
          ← Optimize another document
        </Link>
      </div>
    </div>
  );
}
