export interface DocumentMeta {
  id: string;
  filename: string;
  format: string;
  size_bytes: number;
  pages: number | null;
  estimated_tokens: number;
}

export interface UploadResponse {
  document: DocumentMeta;
}

export type Mode = "safe" | "balanced" | "aggressive";
export type TokenizerName = "gpt" | "claude" | "gemini";

export interface Toggles {
  preserve_tables: boolean;
  preserve_images: boolean;
  preserve_formulas: boolean;
}

export interface ProcessRequest {
  mode: Mode;
  tokenizer: TokenizerName;
  toggles: Toggles;
}

export interface TokenMetrics {
  original_tokens: number;
  optimized_tokens: number;
  reduction_percent: number;
}

export interface CostEstimate {
  original_cost: number;
  optimized_cost: number;
  saved: number;
  currency: string;
}

export interface ProcessResult {
  markdown: string;
  metrics: TokenMetrics;
  cost: CostEstimate;
}

export interface ApiErrorBody {
  code: string;
  message: string;
}
