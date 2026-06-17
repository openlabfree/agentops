import type { FastMCP } from "fastmcp";
import { z } from "zod";
import { railway } from "../config.js";
import { deployBackend } from "../providers/railway.js";

export function registerDeployBackend(server: FastMCP): void {
  server.addTool({
    name: "deploy_backend",
    description:
      "Deploy the FastAPI backend to Railway using railway up (project token + RAILWAY_PROJECT_ID)",
    parameters: z.object({
      service: z
        .string()
        .optional()
        .describe(
          `Railway service name (default: ${railway.defaultService()})`,
        ),
    }),
    execute: async ({ service }) => {
      const result = await deployBackend(service);
      return JSON.stringify(result, null, 2);
    },
  });
}
