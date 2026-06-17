import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { basename, resolve } from "node:path";
import { requireEnv } from "../config.js";

export type UploadImageResult = {
  url: string;
};

function signUploadParams(
  params: Record<string, string>,
  apiSecret: string,
): string {
  const signatureBase = Object.keys(params)
    .sort()
    .map((key) => `${key}=${params[key]}`)
    .join("&");

  return createHash("sha1")
    .update(signatureBase + apiSecret)
    .digest("hex");
}

export async function uploadImage(path: string): Promise<UploadImageResult> {
  const cloudName = requireEnv("CLOUDINARY_CLOUD_NAME");
  const apiKey = requireEnv("CLOUDINARY_API_KEY");
  const apiSecret = requireEnv("CLOUDINARY_API_SECRET");

  const absolutePath = resolve(path);

  if (!existsSync(absolutePath)) {
    throw new Error(`Image file not found: ${absolutePath}`);
  }

  const timestamp = String(Math.floor(Date.now() / 1000));
  const signature = signUploadParams({ timestamp }, apiSecret);

  const fileBuffer = readFileSync(absolutePath);
  const form = new FormData();
  form.append(
    "file",
    new Blob([fileBuffer]),
    basename(absolutePath),
  );
  form.append("api_key", apiKey);
  form.append("timestamp", timestamp);
  form.append("signature", signature);

  const response = await fetch(
    `https://api.cloudinary.com/v1_1/${cloudName}/image/upload`,
    {
      method: "POST",
      body: form,
    },
  );

  if (!response.ok) {
    throw new Error(
      `Cloudinary upload failed: ${response.status} ${await response.text()}`,
    );
  }

  const body = (await response.json()) as { secure_url?: string };

  if (!body.secure_url) {
    throw new Error("Cloudinary upload succeeded but returned no URL");
  }

  return { url: body.secure_url };
}
