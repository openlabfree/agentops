import type { FastMCP } from "fastmcp";
import { z } from "zod";
import { railway } from "../config.js";
import { getBackendEnv, updateBackendEnv } from "../providers/railway.js";

export function registerBackendEnvTools(server: FastMCP): void {
  server.addTool({
    name: "get_backend_env",
    description:
      "Get environment variables for a Railway backend service (RAILWAY_PROJECT_ID)",
    parameters: z.object({
      service: z
        .string()
        .optional()
        .describe(
          `Railway service name (default: ${railway.defaultService()})`,
        ),
    }),
    execute: async ({ service }) => {
      const result = await getBackendEnv(service);
      return JSON.stringify(result, null, 2);
    },
  });

  server.addTool({
    name: "update_backend_env",
    description:
      "Create or update environment variables for a Railway backend service",
    parameters: z.object({
      service: z
        .string()
        .optional()
        .describe(
          `Railway service name (default: ${railway.defaultService()})`,
        ),
      variables: z
        .record(z.string())
        .describe("Key-value pairs to upsert on the service"),
      skip_deploys: z
        .boolean()
        .optional()
        .describe(
          "When true, update variables without triggering a redeploy (default: false)",
        ),
    }),
    execute: async ({ service, variables, skip_deploys }) => {
      const result = await updateBackendEnv({
        serviceName: service,
        variables,
        skipDeploys: skip_deploys,
      });
      return JSON.stringify(result, null, 2);
    },
  });
}
