import { execFile } from "node:child_process";
import { promisify } from "node:util";

const execFileAsync = promisify(execFile);

export async function runCommand(
  command: string,
  args: string[],
  options: {
    cwd: string;
    env?: Record<string, string>;
    timeoutMs?: number;
  },
): Promise<{ stdout: string; stderr: string }> {
  const result = await execFileAsync(command, args, {
    cwd: options.cwd,
    env: { ...process.env, ...options.env },
    maxBuffer: 20 * 1024 * 1024,
    timeout: options.timeoutMs ?? 10 * 60 * 1000,
  });

  return {
    stdout: result.stdout,
    stderr: result.stderr,
  };
}

export function parseTrailingJson<T>(output: string): T | null {
  const lines = output.trim().split("\n");
  for (let index = lines.length - 1; index >= 0; index -= 1) {
    const line = lines[index]?.trim();
    if (!line?.startsWith("{")) {
      continue;
    }
    try {
      return JSON.parse(line) as T;
    } catch {
      // keep scanning
    }
  }

  const start = output.lastIndexOf("{");
  const end = output.lastIndexOf("}");
  if (start === -1 || end === -1 || end <= start) {
    return null;
  }

  try {
    return JSON.parse(output.slice(start, end + 1)) as T;
  } catch {
    return null;
  }
}
