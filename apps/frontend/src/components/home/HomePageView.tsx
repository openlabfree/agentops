import { SiteFooter } from "@/components/layout/SiteFooter";
import { SiteNav } from "@/components/layout/SiteNav";
import { HomePageContent } from "@/components/home/HomeSections";
import type { HomePagePayload, SiteLayout } from "@/lib/types";

type HomePageViewProps = {
  layout: SiteLayout;
  home: HomePagePayload;
};

export function HomePageView({ layout, home }: HomePageViewProps) {
  return (
    <>
      <SiteNav layout={layout} />
      <HomePageContent home={home} />
      <SiteFooter footer={layout.footer} />
    </>
  );
}
