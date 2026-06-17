import type { FastMCP } from "fastmcp";
import { z } from "zod";
import { vercel } from "../config.js";
import { deployFrontend } from "../providers/vercel.js";

export function registerDeployFrontend(server: FastMCP): void {
  server.addTool({
    name: "deploy_frontend",
    description:
      "Deploy the Next.js frontend to Vercel using vercel deploy --prod",
    parameters: z.object({
      project: z
        .string()
        .optional()
        .describe(`Vercel project name (default: ${vercel.defaultProject()})`),
    }),
    execute: async ({ project }) => {
      const result = await deployFrontend(project ?? vercel.defaultProject());
      return JSON.stringify(result, null, 2);
    },
  });
}
