import { FastMCP } from "fastmcp";
import "./config.js";
import { registerBackendEnvTools } from "./tools/backendEnv.js";
import { registerBackendOperationsTools } from "./tools/backendOperations.js";
import { registerDeployBackend } from "./tools/deployBackend.js";
import { registerDeployFrontend } from "./tools/deployFrontend.js";
import { registerFrontendEnvTools } from "./tools/frontendEnv.js";
import { registerListRailwayProject } from "./tools/listRailwayProject.js";
import { registerUploadImage } from "./tools/uploadImage.js";

const server = new FastMCP({
  name: "Sweet MCP",
  version: "0.2.0",
});

registerDeployFrontend(server);
registerDeployBackend(server);
registerListRailwayProject(server);
registerUploadImage(server);
registerBackendEnvTools(server);
registerFrontendEnvTools(server);
registerBackendOperationsTools(server);

server.start({
  transportType: "stdio",
});
