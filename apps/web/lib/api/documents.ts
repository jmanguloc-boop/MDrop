import { apiFetch } from "./client";
import type { ProcessRequest, ProcessResult, UploadResponse } from "./types";

export async function uploadDocument(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  return apiFetch<UploadResponse>("/documents", {
    method: "POST",
    body: formData,
  });
}

export async function processDocument(
  documentId: string,
  request: Partial<ProcessRequest> = {}
): Promise<ProcessResult> {
  return apiFetch<ProcessResult>(`/documents/${documentId}/process`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      mode: request.mode ?? "balanced",
      tokenizer: request.tokenizer ?? "gpt",
      toggles: request.toggles ?? {
        preserve_tables: false,
        preserve_images: false,
        preserve_formulas: false,
      },
    }),
  });
}

export async function getResult(documentId: string): Promise<ProcessResult> {
  return apiFetch<ProcessResult>(`/documents/${documentId}/result`);
}
