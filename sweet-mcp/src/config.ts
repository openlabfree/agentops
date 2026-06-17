import { config } from "dotenv";
import { resolve } from "node:path";

config({ path: resolve(import.meta.dirname, "../.env") });

const repoRoot = resolve(import.meta.dirname, "../..");

export function requireEnv(name: string): string {
  const value = process.env[name]?.trim();
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return value;
}

export function optionalEnv(name: string, fallback: string): string {
  const value = process.env[name]?.trim();
  return value || fallback;
}

export const paths = {
  repoRoot,
  backendRoot: resolve(
    repoRoot,
    optionalEnv("BACKEND_PATH", "apps/backend"),
  ),
  frontendRoot: resolve(
    repoRoot,
    optionalEnv("FRONTEND_PATH", "apps/frontend"),
  ),
};

export const railway = {
  projectId: () => requireEnv("RAILWAY_PROJECT_ID"),
  projectName: () => optionalEnv("RAILWAY_PROJECT_NAME", ""),
  environment: () => optionalEnv("RAILWAY_ENVIRONMENT", "production"),
  defaultService: () => optionalEnv("RAILWAY_SERVICE", "backend"),
};

export const vercel = {
  scope: () => process.env.VERCEL_SCOPE?.trim(),
  defaultProject: () => optionalEnv("VERCEL_PROJECT", "sweet-flower-shop"),
};
