import type { FastMCP } from "fastmcp";
import { z } from "zod";
import { vercel } from "../config.js";
import { getFrontendEnv, updateFrontendEnv } from "../providers/vercel.js";

const envTarget = z.enum(["production", "preview", "development"]);

export function registerFrontendEnvTools(server: FastMCP): void {
  server.addTool({
    name: "get_frontend_env",
    description: "List environment variable keys for a Vercel frontend project",
    parameters: z.object({
      project: z
        .string()
        .optional()
        .describe(`Vercel project name (default: ${vercel.defaultProject()})`),
      target: envTarget
        .optional()
        .describe("Environment target filter (default: production)"),
    }),
    execute: async ({ project, target }) => {
      const result = await getFrontendEnv({ project, target });
      return JSON.stringify(result, null, 2);
    },
  });

  server.addTool({
    name: "update_frontend_env",
    description:
      "Create or update environment variables for a Vercel frontend project",
    parameters: z.object({
      project: z
        .string()
        .optional()
        .describe(`Vercel project name (default: ${vercel.defaultProject()})`),
      variables: z
        .record(z.string())
        .describe("Key-value pairs to upsert on the project"),
      target: z
        .array(envTarget)
        .optional()
        .describe(
          "Deployment targets for the variables (default: [production])",
        ),
    }),
    execute: async ({ project, variables, target }) => {
      const result = await updateFrontendEnv({ project, variables, target });
      return JSON.stringify(result, null, 2);
    },
  });
}
