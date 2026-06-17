import type { ContentSection } from "@/lib/types";

export function findSection(
  sections: ContentSection[],
  sectionKey: string,
): ContentSection | undefined {
  return sections.find((section) => section.sectionKey === sectionKey);
}

export function sectionMedia(
  section: ContentSection | undefined,
  role?: string,
) {
  const media = section?.media ?? [];
  if (!role) {
    return media;
  }
  return media.filter((item) => item.mediaRole === role);
}
