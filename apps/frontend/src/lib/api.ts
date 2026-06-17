import { getApiBaseUrl } from "@/lib/env";
import type { HomePagePayload, SiteLayout } from "@/lib/types";

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function fetchJson<T>(path: string): Promise<T> {
  const response = await fetch(`${getApiBaseUrl()}${path}`, {
    next: { revalidate: 60 },
  });

  if (!response.ok) {
    throw new ApiError(`API request failed: ${path}`, response.status);
  }

  return (await response.json()) as T;
}

export function getSiteLayout(): Promise<SiteLayout> {
  return fetchJson<SiteLayout>("/site-layout");
}

export function getHomePage(): Promise<HomePagePayload> {
  return fetchJson<HomePagePayload>("/home");
}
