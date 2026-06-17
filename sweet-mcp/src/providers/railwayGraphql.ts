import { requireEnv } from "../config.js";

type RailwayGraphqlResponse<T> = {
  data?: T;
  errors?: Array<{ message: string }>;
};

const UUID_RE =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

function isProjectToken(token: string): boolean {
  return UUID_RE.test(token);
}

function authHeaders(token: string): Record<string, string> {
  if (isProjectToken(token)) {
    return { "Project-Access-Token": token };
  }
  return { Authorization: `Bearer ${token}` };
}

export async function railwayQuery<T>(
  query: string,
  variables: Record<string, unknown> = {},
): Promise<T> {
  const token = requireEnv("RAILWAY_TOKEN");

  const response = await fetch("https://backboard.railway.com/graphql/v2", {
    method: "POST",
    headers: {
      ...authHeaders(token),
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ query, variables }),
  });

  if (!response.ok) {
    throw new Error(
      `Railway API request failed: ${response.status} ${await response.text()}`,
    );
  }

  const body = (await response.json()) as RailwayGraphqlResponse<T>;

  if (body.errors?.length) {
    throw new Error(body.errors.map((error) => error.message).join("; "));
  }

  if (!body.data) {
    throw new Error("Railway API returned no data");
  }

  return body.data;
}

export type ServiceNode = {
  id: string;
  name: string;
};

export type EnvironmentNode = {
  id: string;
  name: string;
};

export type ProjectNode = {
  id: string;
  name: string;
  services: {
    edges: Array<{ node: ServiceNode }>;
  };
  environments: {
    edges: Array<{ node: EnvironmentNode }>;
  };
};

export type DeploymentNode = {
  id: string;
  status: string;
  createdAt: string;
  url?: string | null;
};

export type LogEntry = {
  message: string;
  timestamp: string;
  severity?: string | null;
};

export async function getProject(projectId: string): Promise<ProjectNode> {
  const data = await railwayQuery<{ project: ProjectNode }>(
    `query Project($id: String!) {
      project(id: $id) {
        id
        name
        services {
          edges {
            node {
              id
              name
            }
          }
        }
        environments {
          edges {
            node {
              id
              name
            }
          }
        }
      }
    }`,
    { id: projectId },
  );

  return data.project;
}

export function findService(
  project: ProjectNode,
  serviceName: string,
): ServiceNode {
  const match = project.services.edges.find(
    (edge) => edge.node.name === serviceName,
  )?.node;

  if (!match) {
    const available = project.services.edges
      .map((edge) => edge.node.name)
      .join(", ");
    throw new Error(
      `Railway service not found: ${serviceName}. Available: ${available || "none"}`,
    );
  }

  return match;
}

export function findEnvironment(
  project: ProjectNode,
  environmentName: string,
): EnvironmentNode {
  const match =
    project.environments.edges.find(
      (edge) =>
        edge.node.name.toLowerCase() === environmentName.toLowerCase(),
    )?.node ?? project.environments.edges[0]?.node;

  if (!match) {
    throw new Error(`No Railway environment found in project ${project.name}`);
  }

  return match;
}
