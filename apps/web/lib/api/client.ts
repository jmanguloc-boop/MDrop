import { API_BASE_URL } from "@/lib/constants";
import type { ApiErrorBody } from "./types";

export class ApiError extends Error {
  code: string;
  status: number;

  constructor(status: number, body: ApiErrorBody) {
    super(body.message);
    this.code = body.code;
    this.status = status;
  }
}

async function throwApiError(response: Response): Promise<never> {
  let body: ApiErrorBody;
  try {
    body = await response.json();
  } catch {
    body = { code: "unknown_error", message: response.statusText || "Request failed" };
  }
  throw new ApiError(response.status, body);
}

export async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, init);
  } catch {
    throw new ApiError(0, {
      code: "network_error",
      message: "Could not reach the MDrop API. Is the backend running?",
    });
  }
  if (!response.ok) {
    await throwApiError(response);
  }
  return (await response.json()) as T;
}
