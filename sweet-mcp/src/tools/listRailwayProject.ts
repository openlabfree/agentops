import type { FastMCP } from "fastmcp";
import { z } from "zod";
import { getRailwayProjectSummary } from "../providers/railway.js";

export function registerListRailwayProject(server: FastMCP): void {
  server.addTool({
    name: "list_railway_project",
    description:
      "List services and environment for the configured Railway project (RAILWAY_PROJECT_ID)",
    parameters: z.object({}),
    execute: async () => {
      const result = await getRailwayProjectSummary();
      return JSON.stringify(result, null, 2);
    },
  });
}
