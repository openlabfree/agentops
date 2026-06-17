import type { FastMCP } from "fastmcp";
import { z } from "zod";
import { railway } from "../config.js";
import {
  getBackendDeploymentLogs,
  getBackendServiceLogs,
  listBackendDeployments,
  restartBackend,
} from "../providers/railway.js";

export function registerBackendOperationsTools(server: FastMCP): void {
  server.addTool({
    name: "restart_backend",
    description:
      "Restart the latest active Railway backend deployment without rebuilding",
    parameters: z.object({
      service: z
        .string()
        .optional()
        .describe(
          `Railway service name (default: ${railway.defaultService()})`,
        ),
    }),
    execute: async ({ service }) => {
      const result = await restartBackend(service);
      return JSON.stringify(result, null, 2);
    },
  });

  server.addTool({
    name: "list_backend_deployments",
    description: "List recent Railway deployments for a backend service",
    parameters: z.object({
      service: z
        .string()
        .optional()
        .describe(
          `Railway service name (default: ${railway.defaultService()})`,
        ),
      limit: z
        .number()
        .int()
        .min(1)
        .max(50)
        .optional()
        .describe("Maximum deployments to return (default: 10)"),
    }),
    execute: async ({ service, limit }) => {
      const result = await listBackendDeployments({ serviceName: service, limit });
      return JSON.stringify(result, null, 2);
    },
  });

  server.addTool({
    name: "get_backend_logs",
    description:
      "Get recent runtime logs for a Railway backend service from the environment log stream",
    parameters: z.object({
      service: z
        .string()
        .optional()
        .describe(
          `Railway service name (default: ${railway.defaultService()})`,
        ),
      limit: z
        .number()
        .int()
        .min(1)
        .max(500)
        .optional()
        .describe("Maximum log lines to return (default: 100)"),
      filter: z
        .string()
        .optional()
        .describe(
          "Railway log filter expression (default: @service:<serviceId>)",
        ),
    }),
    execute: async ({ service, limit, filter }) => {
      const result = await getBackendServiceLogs({
        serviceName: service,
        limit,
        filter,
      });
      return JSON.stringify(result, null, 2);
    },
  });

  server.addTool({
    name: "get_backend_deployment_logs",
    description:
      "Get build and runtime logs for a Railway deployment (latest active deployment if deployment_id is omitted)",
    parameters: z.object({
      deployment_id: z
        .string()
        .optional()
        .describe("Railway deployment ID (defaults to latest active deployment)"),
      service: z
        .string()
        .optional()
        .describe(
          `Railway service name when resolving latest deployment (default: ${railway.defaultService()})`,
        ),
      limit: z
        .number()
        .int()
        .min(1)
        .max(500)
        .optional()
        .describe("Maximum log lines per log type (default: 200)"),
    }),
    execute: async ({ deployment_id, service, limit }) => {
      const result = await getBackendDeploymentLogs({
        deploymentId: deployment_id,
        serviceName: service,
        limit,
      });
      return JSON.stringify(result, null, 2);
    },
  });
}
