import Image from "next/image";
import type { MediaAsset } from "@/lib/types";

function isPlaceholderUrl(url: string): boolean {
  return url.includes("placeholder.local");
}

type MediaImageProps = {
  asset: MediaAsset;
  className?: string;
  fill?: boolean;
  sizes?: string;
  priority?: boolean;
};

export function MediaImage({
  asset,
  className = "",
  fill = false,
  sizes,
  priority = false,
}: MediaImageProps) {
  const alt = asset.altText ?? "";
  const placeholder = isPlaceholderUrl(asset.url);

  if (placeholder) {
    return (
      <div
        className={[
          "flex items-center justify-center bg-[#f3efe8] text-sm font-medium text-text-caption",
          fill ? "absolute inset-0" : "aspect-[4/3] w-full",
          className,
        ].join(" ")}
        role="img"
        aria-label={alt || "Image placeholder"}
      >
        {alt ? <span className="px-4 text-center">{alt}</span> : null}
      </div>
    );
  }

  if (fill) {
    return (
      <Image
        src={asset.url}
        alt={alt}
        fill
        className={className}
        sizes={sizes}
        priority={priority}
      />
    );
  }

  return (
    <Image
      src={asset.url}
      alt={alt}
      width={asset.width ?? 800}
      height={asset.height ?? 600}
      className={className}
      sizes={sizes}
      priority={priority}
    />
  );
}
