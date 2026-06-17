import type { NavigationTarget } from "@/lib/types";

export function hrefFromTarget(target: NavigationTarget): string {
  if (target.type === "internal_route") {
    return target.value.startsWith("/") ? target.value : `/${target.value}`;
  }
  if (target.type === "mailto") {
    return target.value.startsWith("mailto:") ? target.value : `mailto:${target.value}`;
  }
  return target.value;
}
