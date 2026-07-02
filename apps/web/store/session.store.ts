import { create } from "zustand";

import type { DocumentMeta, ProcessResult } from "@/lib/api/types";

interface SessionState {
  document: DocumentMeta | null;
  result: ProcessResult | null;
  setDocument: (document: DocumentMeta | null) => void;
  setResult: (result: ProcessResult | null) => void;
  reset: () => void;
}

export const useSessionStore = create<SessionState>((set) => ({
  document: null,
  result: null,
  setDocument: (document) => set({ document }),
  setResult: (result) => set({ result }),
  reset: () => set({ document: null, result: null }),
}));
