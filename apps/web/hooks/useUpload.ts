"use client";

import { useCallback, useState } from "react";
import { useRouter } from "next/navigation";

import { ApiError } from "@/lib/api/client";
import { processDocument, uploadDocument } from "@/lib/api/documents";
import { ALLOWED_EXTENSIONS, MAX_UPLOAD_SIZE_BYTES } from "@/lib/constants";
import { useSessionStore } from "@/store/session.store";

export type UploadStatus = "idle" | "uploading" | "processing" | "success" | "error";

function validateFile(file: File): string | null {
  const ext = "." + (file.name.split(".").pop()?.toLowerCase() ?? "");
  if (!ALLOWED_EXTENSIONS.includes(ext)) {
    return `Unsupported file type "${ext || "unknown"}". Supported: ${ALLOWED_EXTENSIONS.join(", ")}`;
  }
  if (file.size > MAX_UPLOAD_SIZE_BYTES) {
    return `File exceeds the ${Math.round(MAX_UPLOAD_SIZE_BYTES / (1024 * 1024))} MB limit.`;
  }
  return null;
}

export function useUpload() {
  const router = useRouter();
  const setDocument = useSessionStore((s) => s.setDocument);
  const setResult = useSessionStore((s) => s.setResult);
  const [status, setStatus] = useState<UploadStatus>("idle");
  const [error, setError] = useState<string | null>(null);

  const upload = useCallback(
    async (file: File) => {
      setError(null);

      const validationError = validateFile(file);
      if (validationError) {
        setStatus("error");
        setError(validationError);
        return;
      }

      try {
        setStatus("uploading");
        const { document } = await uploadDocument(file);
        setDocument(document);

        setStatus("processing");
        const result = await processDocument(document.id);
        setResult(result);

        setStatus("success");
        router.push("/results");
      } catch (err) {
        setStatus("error");
        setError(
          err instanceof ApiError
            ? err.message
            : "Something went wrong while uploading. Please try again."
        );
      }
    },
    [router, setDocument, setResult]
  );

  return { upload, status, error };
}
