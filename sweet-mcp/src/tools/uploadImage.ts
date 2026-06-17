import type { FastMCP } from "fastmcp";
import { z } from "zod";
import { uploadImage } from "../providers/cloudinary.js";

export function registerUploadImage(server: FastMCP): void {
  server.addTool({
    name: "upload_image",
    description: "Upload an image file to Cloudinary",
    parameters: z.object({
      path: z.string().describe("Local path to the image file"),
    }),
    execute: async ({ path }) => {
      const result = await uploadImage(path);
      return JSON.stringify(result, null, 2);
    },
  });
}
