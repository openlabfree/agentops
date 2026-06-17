import { optionalEnv, paths, railway, requireEnv } from "../config.js";
import { parseTrailingJson, runCommand } from "../util/exec.js";
import {
  type DeploymentNode,
  type LogEntry,
  findEnvironment,
  findService,
  getProject,
  railwayQuery,
} from "./railwayGraphql.js";

type RailwayDeployJson = {
  status?: string;
  deployment?: {
    url?: string;
  };
  message?: string;
};

export type DeployBackendResult = {
  status: "success";
  project: string;
  service: string;
  url?: string;
  message?: string;
};

export type RailwayProjectSummary = {
  id: string;
  name: string;
  environment: string;
  services: Array<{ id: string; name: string }>;
};

type RailwayContext = {
  projectId: string;
  projectName: string;
  environmentId: string;
  environmentName: string;
  serviceId: string;
  serviceName: string;
};

async function resolveContext(serviceName?: string): Promise<RailwayContext> {
  const projectId = railway.projectId();
  const project = await getProject(projectId);
  const environment = findEnvironment(project, railway.environment());
  const service = findService(project, serviceName || railway.defaultService());

  return {
    projectId,
    projectName: project.name,
    environmentId: environment.id,
    environmentName: environment.name,
    serviceId: service.id,
    serviceName: service.name,
  };
}

export async function getRailwayProjectSummary(): Promise<RailwayProjectSummary> {
  const ctx = await resolveContext();

  return {
    id: ctx.projectId,
    name: ctx.projectName,
    environment: ctx.environmentName,
    services: (await getProject(ctx.projectId)).services.edges.map(
      (edge) => edge.node,
    ),
  };
}

export async function deployBackend(
  serviceName?: string,
): Promise<DeployBackendResult> {
  const ctx = await resolveContext(serviceName);
  const token = requireEnv("RAILWAY_TOKEN");

  const args = [
    "@railway/cli@latest",
    "up",
    "-p",
    ctx.projectId,
    "-e",
    ctx.environmentName,
    "-s",
    ctx.serviceName,
    "-d",
    "-y",
  ];

  const { stdout, stderr } = await runCommand("npx", args, {
    cwd: paths.backendRoot,
    env: {
      RAILWAY_TOKEN: token,
    },
    timeoutMs: 15 * 60 * 1000,
  });

  const output = `${stdout}\n${stderr}`;
  const parsed = parseTrailingJson<RailwayDeployJson>(output);
  const url = parsed?.deployment?.url;

  return {
    status: "success",
    project: ctx.projectName,
    service: ctx.serviceName,
    url,
    message:
      parsed?.message ??
      optionalEnv("RAILWAY_DEPLOY_MESSAGE", "Backend deployment started on Railway"),
  };
}

export type RailwayVariablesResult = {
  status: "success";
  project: string;
  service: string;
  environment: string;
  variables: Record<string, string>;
};

export async function getBackendEnv(
  serviceName?: string,
): Promise<RailwayVariablesResult> {
  const ctx = await resolveContext(serviceName);

  const data = await railwayQuery<{
    variables: Record<string, string>;
  }>(
    `query Variables($projectId: String!, $environmentId: String!, $serviceId: String) {
      variables(projectId: $projectId, environmentId: $environmentId, serviceId: $serviceId)
    }`,
    {
      projectId: ctx.projectId,
      environmentId: ctx.environmentId,
      serviceId: ctx.serviceId,
    },
  );

  return {
    status: "success",
    project: ctx.projectName,
    service: ctx.serviceName,
    environment: ctx.environmentName,
    variables: data.variables,
  };
}

export type UpdateBackendEnvResult = {
  status: "success";
  project: string;
  service: string;
  environment: string;
  updated: string[];
  skipDeploys: boolean;
};

export async function updateBackendEnv(options: {
  serviceName?: string;
  variables: Record<string, string>;
  skipDeploys?: boolean;
}): Promise<UpdateBackendEnvResult> {
  const ctx = await resolveContext(options.serviceName);
  const skipDeploys = options.skipDeploys ?? false;

  if (Object.keys(options.variables).length === 0) {
    throw new Error("At least one variable is required");
  }

  await railwayQuery<{ variableCollectionUpsert: boolean }>(
    `mutation UpsertVariables($input: VariableCollectionUpsertInput!) {
      variableCollectionUpsert(input: $input)
    }`,
    {
      input: {
        projectId: ctx.projectId,
        environmentId: ctx.environmentId,
        serviceId: ctx.serviceId,
        variables: options.variables,
        skipDeploys,
      },
    },
  );

  return {
    status: "success",
    project: ctx.projectName,
    service: ctx.serviceName,
    environment: ctx.environmentName,
    updated: Object.keys(options.variables),
    skipDeploys,
  };
}

export type RestartBackendResult = {
  status: "success";
  project: string;
  service: string;
  deploymentId: string;
  message: string;
};

export async function restartBackend(
  serviceName?: string,
): Promise<RestartBackendResult> {
  const ctx = await resolveContext(serviceName);
  const deployment = await getLatestActiveDeployment(ctx);

  const data = await railwayQuery<{
    deploymentRestart: { id: string; status: string };
  }>(
    `mutation RestartDeployment($id: String!) {
      deploymentRestart(id: $id) {
        id
        status
      }
    }`,
    { id: deployment.id },
  );

  return {
    status: "success",
    project: ctx.projectName,
    service: ctx.serviceName,
    deploymentId: data.deploymentRestart.id,
    message: `Restarted deployment ${data.deploymentRestart.id} (${data.deploymentRestart.status})`,
  };
}

export type ListBackendDeploymentsResult = {
  status: "success";
  project: string;
  service: string;
  environment: string;
  deployments: DeploymentNode[];
};

export async function listBackendDeployments(options?: {
  serviceName?: string;
  limit?: number;
}): Promise<ListBackendDeploymentsResult> {
  const ctx = await resolveContext(options?.serviceName);
  const limit = options?.limit ?? 10;

  const data = await railwayQuery<{
    deployments: { edges: Array<{ node: DeploymentNode }> };
  }>(
    `query Deployments($input: DeploymentListInput!, $first: Int) {
      deployments(input: $input, first: $first) {
        edges {
          node {
            id
            status
            createdAt
            url
          }
        }
      }
    }`,
    {
      input: {
        projectId: ctx.projectId,
        environmentId: ctx.environmentId,
        serviceId: ctx.serviceId,
      },
      first: limit,
    },
  );

  return {
    status: "success",
    project: ctx.projectName,
    service: ctx.serviceName,
    environment: ctx.environmentName,
    deployments: data.deployments.edges.map((edge) => edge.node),
  };
}

export type BackendLogsResult = {
  status: "success";
  project: string;
  service: string;
  environment: string;
  logs: LogEntry[];
};

export async function getBackendServiceLogs(options?: {
  serviceName?: string;
  limit?: number;
  filter?: string;
}): Promise<BackendLogsResult> {
  const ctx = await resolveContext(options?.serviceName);
  const limit = options?.limit ?? 100;
  const filter = options?.filter ?? `@service:${ctx.serviceId}`;

  const data = await railwayQuery<{ environmentLogs: LogEntry[] }>(
    `query ServiceLogs($environmentId: String!, $filter: String, $afterLimit: Int) {
      environmentLogs(
        environmentId: $environmentId
        filter: $filter
        afterLimit: $afterLimit
      ) {
        message
        timestamp
        severity
      }
    }`,
    {
      environmentId: ctx.environmentId,
      filter,
      afterLimit: limit,
    },
  );

  return {
    status: "success",
    project: ctx.projectName,
    service: ctx.serviceName,
    environment: ctx.environmentName,
    logs: data.environmentLogs,
  };
}

export type DeploymentLogsResult = {
  status: "success";
  deploymentId: string;
  buildLogs: LogEntry[];
  runtimeLogs: LogEntry[];
};

export async function getBackendDeploymentLogs(options: {
  deploymentId?: string;
  serviceName?: string;
  limit?: number;
}): Promise<DeploymentLogsResult> {
  const limit = options.limit ?? 200;
  let deploymentId = options.deploymentId;

  if (!deploymentId) {
    const ctx = await resolveContext(options.serviceName);
    const deployment = await getLatestActiveDeployment(ctx);
    deploymentId = deployment.id;
  }

  const [buildData, runtimeData] = await Promise.all([
    railwayQuery<{ buildLogs: LogEntry[] }>(
      `query BuildLogs($deploymentId: String!, $limit: Int) {
        buildLogs(deploymentId: $deploymentId, limit: $limit) {
          message
          timestamp
          severity
        }
      }`,
      { deploymentId, limit },
    ),
    railwayQuery<{ deploymentLogs: LogEntry[] }>(
      `query DeploymentLogs($deploymentId: String!, $limit: Int) {
        deploymentLogs(deploymentId: $deploymentId, limit: $limit) {
          message
          timestamp
          severity
        }
      }`,
      { deploymentId, limit },
    ),
  ]);

  return {
    status: "success",
    deploymentId,
    buildLogs: buildData.buildLogs,
    runtimeLogs: runtimeData.deploymentLogs,
  };
}

async function getLatestActiveDeployment(
  ctx: RailwayContext,
): Promise<DeploymentNode> {
  const data = await railwayQuery<{
    deployments: { edges: Array<{ node: DeploymentNode }> };
  }>(
    `query LatestDeployment($input: DeploymentListInput!, $first: Int) {
      deployments(input: $input, first: $first) {
        edges {
          node {
            id
            status
            createdAt
          }
        }
      }
    }`,
    {
      input: {
        projectId: ctx.projectId,
        environmentId: ctx.environmentId,
        serviceId: ctx.serviceId,
      },
      first: 20,
    },
  );

  const active = data.deployments.edges
    .map((edge) => edge.node)
    .find((deployment) =>
      ["SUCCESS", "CRASHED", "DEPLOYING", "BUILDING"].includes(
        deployment.status,
      ),
    );

  if (!active) {
    throw new Error(
      `No active deployment found for service ${ctx.serviceName}`,
    );
  }

  return active;
}
