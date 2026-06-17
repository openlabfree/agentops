import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { paths, requireEnv, vercel } from "../config.js";
import { parseTrailingJson, runCommand } from "../util/exec.js";

type VercelEnvTarget = "production" | "preview" | "development";

type VercelProjectLink = {
  projectId?: string;
  orgId?: string;
  projectName?: string;
};

type VercelEnvVar = {
  id: string;
  key: string;
  value: string;
  target: VercelEnvTarget[];
  type: string;
};

async function readLinkedProject(project: string): Promise<VercelProjectLink> {
  try {
    const raw = await readFile(
      resolve(paths.frontendRoot, ".vercel/project.json"),
      "utf8",
    );
    return JSON.parse(raw) as VercelProjectLink;
  } catch {
    return { projectName: project };
  }
}

function vercelApiUrl(path: string, scope?: string): string {
  const url = new URL(`https://api.vercel.com${path}`);
  if (scope) {
    url.searchParams.set("teamId", scope);
  }
  return url.toString();
}

async function vercelFetch<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const token = requireEnv("VERCEL_TOKEN");
  const scope = vercel.scope();

  const response = await fetch(vercelApiUrl(path, scope), {
    ...init,
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
      ...init.headers,
    },
  });

  if (!response.ok) {
    throw new Error(
      `Vercel API request failed: ${response.status} ${await response.text()}`,
    );
  }

  return (await response.json()) as T;
}

type VercelDeployJson = {
  status?: string;
  deployment?: {
    url?: string;
  };
  message?: string;
};

export type DeployFrontendResult = {
  status: "success";
  url: string;
  message?: string;
};

function extractUrl(output: string, project: string): string {
  const parsed = parseTrailingJson<VercelDeployJson>(output);
  if (parsed?.deployment?.url) {
    return parsed.deployment.url.startsWith("http")
      ? parsed.deployment.url
      : `https://${parsed.deployment.url}`;
  }

  const aliased = output.match(/Aliased\s+(https:\/\/\S+)/i);
  if (aliased?.[1]) {
    return aliased[1];
  }

  const production = output.match(/Production\s+(https:\/\/\S+)/i);
  if (production?.[1]) {
    return production[1];
  }

  return `https://${project}.vercel.app`;
}

export async function deployFrontend(
  project: string,
): Promise<DeployFrontendResult> {
  const token = requireEnv("VERCEL_TOKEN");
  const scope = vercel.scope();

  const args = [
    "vercel@latest",
    "deploy",
    "--prod",
    "--yes",
    "--token",
    token,
  ];

  if (scope) {
    args.push("--scope", scope);
  }

  const { stdout, stderr } = await runCommand("npx", args, {
    cwd: paths.frontendRoot,
    timeoutMs: 15 * 60 * 1000,
  });

  const output = `${stdout}\n${stderr}`;
  const url = extractUrl(output, project);
  const parsed = parseTrailingJson<VercelDeployJson>(output);

  return {
    status: "success",
    url,
    message: parsed?.message ?? `Deployed ${project} to Vercel`,
  };
}

export type FrontendEnvResult = {
  status: "success";
  project: string;
  target: VercelEnvTarget;
  variables: Array<{ key: string; type: string; target: VercelEnvTarget[] }>;
};

export async function getFrontendEnv(options?: {
  project?: string;
  target?: VercelEnvTarget;
}): Promise<FrontendEnvResult> {
  const project = options?.project ?? vercel.defaultProject();
  const target = options?.target ?? "production";
  const linked = await readLinkedProject(project);
  const projectRef = linked.projectId ?? linked.projectName ?? project;

  const data = await vercelFetch<{ envs: VercelEnvVar[] }>(
    `/v9/projects/${projectRef}/env`,
  );

  const variables = data.envs
    .filter((envVar) => envVar.target.includes(target))
    .map((envVar) => ({
      key: envVar.key,
      type: envVar.type,
      target: envVar.target,
    }));

  return {
    status: "success",
    project,
    target,
    variables,
  };
}

export type UpdateFrontendEnvResult = {
  status: "success";
  project: string;
  target: VercelEnvTarget[];
  updated: string[];
};

export async function updateFrontendEnv(options: {
  project?: string;
  variables: Record<string, string>;
  target?: VercelEnvTarget[];
}): Promise<UpdateFrontendEnvResult> {
  const project = options.project ?? vercel.defaultProject();
  const target = options.target ?? ["production"];
  const linked = await readLinkedProject(project);
  const projectRef = linked.projectId ?? linked.projectName ?? project;

  if (Object.keys(options.variables).length === 0) {
    throw new Error("At least one variable is required");
  }

  const payload = Object.entries(options.variables).map(([key, value]) => ({
    key,
    value,
    type: "encrypted",
    target,
  }));

  await vercelFetch(`/v10/projects/${projectRef}/env?upsert=true`, {
    method: "POST",
    body: JSON.stringify(payload),
  });

  return {
    status: "success",
    project,
    target,
    updated: Object.keys(options.variables),
  };
}
