# Sweet MCP

Minimal deployment MCP for the Flower Shop workshop.

```
Cursor Agent → Sweet MCP → Vercel / Railway / Cloudinary
```

Agents call MCP tools. Only the MCP server reads infrastructure secrets.

## Tools

| Tool | Input | Output |
|------|-------|--------|
| `deploy_frontend` | `{ "project": "sweet-flower-shop" }` (optional) | `{ "status": "success", "url": "https://..." }` |
| `deploy_backend` | `{ "service": "backend" }` (optional) | `{ "status": "success", "project": "...", "url": "..." }` |
| `list_railway_project` | `{}` | Project id, services, environment |
| `get_backend_env` | `{ "service": "backend" }` (optional) | Service environment variables |
| `update_backend_env` | `{ "variables": { "KEY": "value" }, "skip_deploys": false }` | Updated variable keys |
| `get_frontend_env` | `{ "project": "sweet-flower-shop", "target": "production" }` (optional) | Env variable keys for target |
| `update_frontend_env` | `{ "variables": { "KEY": "value" }, "target": ["production"] }` | Updated variable keys |
| `restart_backend` | `{ "service": "backend" }` (optional) | Restarted deployment id |
| `list_backend_deployments` | `{ "limit": 10 }` (optional) | Recent deployment list |
| `get_backend_logs` | `{ "limit": 100 }` (optional) | Service runtime logs |
| `get_backend_deployment_logs` | `{ "deployment_id": "..." }` (optional) | Build + runtime logs |
| `upload_image` | `{ "path": "./rose.jpg" }` | `{ "url": "https://res.cloudinary.com/..." }` |

---

## 1. Prerequisites

Install **one** runtime:

- **Bun** (recommended): https://bun.sh
- **Node.js 20+** (fallback): https://nodejs.org

Verify:

```bash
bun --version
# or
node --version
```

---

## 2. Install dependencies

From the repo root:

```bash
cd sweet-mcp
npm install
```

---

## 3. Configure secrets

Copy the example env file and fill in your tokens:

```bash
cp .env.example .env
```

Edit `.env`:

```bash
VERCEL_TOKEN=your_vercel_token
VERCEL_SCOPE=your_vercel_team_slug
VERCEL_PROJECT=sweet-flower-shop

RAILWAY_TOKEN=your_railway_project_token
RAILWAY_PROJECT_ID=your_railway_project_uuid
RAILWAY_PROJECT_NAME=hopeful-curiosity
RAILWAY_SERVICE=backend
RAILWAY_ENVIRONMENT=production

CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

`deploy_backend` uses `npx @railway/cli up` with the project token and `RAILWAY_PROJECT_ID`.
`deploy_frontend` uses `npx vercel deploy --prod` from `apps/frontend`.

Secrets stay in `.env` only. Never put them in Cursor chat, specs, or code.

---

## 4. Smoke-test the server (optional)

The MCP uses **stdio** transport. Cursor starts and manages the process — you normally do not run it manually.

To confirm dependencies are installed:

```bash
# Bun
bun run src/server.ts

# Node fallback
npm run start:node
```

The process will sit idle with no output. That is expected. Press `Ctrl+C` to stop.

Interactive tool testing (optional):

```bash
npx fastmcp dev src/server.ts
```

---

## 5. Connect from Cursor

### Option A — Project config (recommended for the workshop)

Create or edit **`.cursor/mcp.json`** at the repo root (`agentops/.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "sweet-mcp": {
      "command": "/Users/logpoint/.nvm/versions/node/v22.17.0/bin/node",
      "args": [
        "/Users/logpoint/Developer/agentops/sweet-mcp/node_modules/tsx/dist/cli.mjs",
        "/Users/logpoint/Developer/agentops/sweet-mcp/src/server.ts"
      ]
    }
  }
}
```

Use **absolute paths** for `command` and all `args`. Cursor resolves relative paths from the workspace root, not from `cwd`, so `node_modules/tsx/...` will fail unless fully qualified.

> **Do not use `npm run`** in MCP config. npm prints script banners to stdout, which breaks the MCP stdio protocol and causes `Connection closed` errors.

If you use **Bun**:

```json
{
  "mcpServers": {
    "sweet-mcp": {
      "command": "bun",
      "args": ["run", "src/server.ts"],
      "cwd": "/Users/logpoint/Developer/agentops/sweet-mcp"
    }
  }
}
```

### Option B — Global config

Edit **`~/.cursor/mcp.json`** and add the same `sweet-mcp` block alongside your other servers (e.g. Figma).

### Option C — Cursor Settings UI

1. Open **Cursor Settings** (`Cmd + ,` on macOS).
2. Go to **MCP** (or search “MCP”).
3. Click **Add new MCP server**.
4. Use the same `command`, `args`, and `cwd` values from Option A.

---

## 6. Reload MCP in Cursor

After saving the config:

1. Open the **Command Palette** (`Cmd + Shift + P`).
2. Run **“MCP: List Servers”** or **“Developer: Reload Window”**.
3. Or toggle the MCP server off and on in **Settings → MCP**.

You should see **sweet-mcp** with a green connected status.

---

## 7. Verify the tools are available

1. Open a **new Agent chat** in this workspace.
2. In **Settings → MCP**, confirm `sweet-mcp` shows tools including:
   - `deploy_frontend` / `deploy_backend`
   - `get_backend_env` / `update_backend_env`
   - `get_frontend_env` / `update_frontend_env`
   - `restart_backend`
   - `list_backend_deployments`
   - `get_backend_logs` / `get_backend_deployment_logs`
   - `upload_image`
3. Ask the agent, for example:

   > Deploy the frontend project `sweet-flower-shop`.

The agent should call `deploy_frontend` instead of hitting Vercel directly.

---

## 8. Example prompts

```
Deploy the frontend for project sweet-flower-shop.
```

```
Set backend env CORS_ORIGINS=https://sweet-flower-shop.vercel.app on Railway.
```

```
Restart the backend service on Railway.
```

```
Show the latest backend deployment logs.
```

```
Redeploy the backend service flower-api on Railway.
```

```
Upload the image at ./rose.jpg to Cloudinary.
```

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| MCP shows red / disconnected | Check `cwd` is an **absolute** path to `sweet-mcp` |
| `Missing required environment variable` | Fill in `.env` in `sweet-mcp/` |
| `command not found: bun` | Use the `npm` + `start:node` config instead |
| `command not found: tsx` | Run `npm install` inside `sweet-mcp` |
| `Connection closed` (-32000) | Do **not** use `npm run` — call `node` + `tsx` directly (see config above) |
| Tools not visible to agent | Reload window; start a **new** chat |
| Vercel/Railway/Cloudinary errors | Token or project/service name is wrong |

---

## Architecture reminder

```
Agent  →  MCP tools  →  Providers  →  Infrastructure APIs
```

Agents must **not** call Vercel, Railway, or Cloudinary directly. All deployment goes through Sweet MCP.
