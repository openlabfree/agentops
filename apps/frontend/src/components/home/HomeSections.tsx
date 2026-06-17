import type {
  ContentSection,
  HomePagePayload,
  MediaAsset,
  Promotion,
  ServiceWithPresentation,
} from "@/lib/types";
import { findSection, sectionMedia } from "@/lib/sections";
import { Button, Divider } from "@/components/ui/primitives";
import { MediaImage } from "@/components/ui/MediaImage";

const pageX =
  "px-[var(--spacing-page-x-mobile)] md:px-[var(--spacing-page-x-tablet)] lg:px-[var(--spacing-page-x-desktop)]";

export function PromoSticker({ promotion }: { promotion: Promotion }) {
  return (
    <div className="absolute bottom-6 left-6 z-10 flex size-40 flex-col items-center justify-center rounded-full border-2 border-text-body bg-background-primary/95 p-4 text-center">
      <p className="text-sm font-bold uppercase tracking-[0.28px] text-text-caption">
        {promotion.badgeLabel}
      </p>
      <p className="mt-1 text-2xl font-medium leading-tight tracking-[-0.24px] text-text-headline">
        {promotion.offerText}
      </p>
      {promotion.qualifierLabel ? (
        <p className="mt-1 text-xs font-bold uppercase tracking-[0.28px] text-text-caption">
          {promotion.qualifierLabel}
        </p>
      ) : null}
    </div>
  );
}

export function HomeHero({
  heroSection,
  carouselSection,
  promotion,
}: {
  heroSection?: ContentSection;
  carouselSection?: ContentSection;
  promotion: Promotion | null;
}) {
  const carouselItems = sectionMedia(carouselSection);
  const heroMedia =
    sectionMedia(heroSection, "hero")[0]?.media ??
    heroSection?.media?.[0]?.media ??
    carouselItems[0]?.media;

  return (
    <section className={`${pageX} pt-10 md:pt-14`}>
      <div className="relative mx-auto max-w-[var(--width-content-max)] overflow-hidden rounded-[var(--radius-lg)]">
        <div className="relative min-h-[320px] md:min-h-[570px]">
          {heroMedia ? (
            <MediaImage
              asset={heroMedia}
              fill
              priority
              sizes="(max-width: 768px) 100vw, 1280px"
              className="object-cover"
            />
          ) : (
            <div className="absolute inset-0 bg-[#f3efe8]" aria-hidden />
          )}
          {promotion ? <PromoSticker promotion={promotion} /> : null}
        </div>
      </div>
    </section>
  );
}

export function ContentBlockSection({ section }: { section: ContentSection }) {
  const cta = section.callToActions?.[0];
  return (
    <section className={`${pageX} py-[var(--spacing-section-sm)]`}>
      <div className="mx-auto flex max-w-[720px] flex-col items-center gap-6 text-center">
        {section.eyebrow ? (
          <p className="text-sm font-bold uppercase tracking-[0.28px] text-text-caption">
            {section.eyebrow}
          </p>
        ) : null}
        {section.headline ? (
          <h2 className="text-[clamp(2rem,5vw,40px)] font-bold leading-[1.1] tracking-[-1px] text-text-headline">
            {section.headline}
          </h2>
        ) : null}
        {cta ? <Button label={cta.label} target={cta.target} /> : null}
      </div>
    </section>
  );
}

export function ImageCarouselSection({ section }: { section: ContentSection }) {
  const items = [...(section.media ?? [])].sort(
    (a, b) => a.displayOrder - b.displayOrder,
  );

  return (
    <section className={`${pageX} pb-[var(--spacing-section-sm)]`}>
      <div className="mx-auto max-w-[var(--width-content-max)]">
        <div className="flex gap-5 overflow-x-auto pb-2">
          {items.map((item) => (
            <div
              key={item.media.id}
              className="h-[300px] w-[300px] shrink-0 overflow-hidden rounded-[var(--radius-lg)]"
            >
              <MediaImage
                asset={item.media}
                className="size-full object-cover"
                sizes="300px"
              />
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export function WhatWeDoTitle({ section }: { section: ContentSection }) {
  return (
    <section className={`${pageX}`}>
      <div className="mx-auto max-w-[var(--width-content-max)] py-10 text-center md:py-14">
        {section.headline ? (
          <h2 className="text-[clamp(2rem,6vw,50px)] font-bold uppercase leading-[1.4] tracking-[-1px] text-text-headline">
            {section.headline}
          </h2>
        ) : null}
        {section.body ? (
          <p className="mx-auto mt-4 max-w-[720px] text-base leading-[1.4] tracking-[-0.4px] text-text-body">
            {section.body}
          </p>
        ) : null}
        <Divider className="mt-10" />
      </div>
    </section>
  );
}

export function ServiceListItem({
  service,
  showNumber = true,
}: {
  service: ServiceWithPresentation;
  showNumber?: boolean;
}) {
  const order = service.presentation.displayOrder ?? 0;
  const image = service.presentation.image;

  return (
    <article className="py-8">
      <div className="grid gap-8 md:grid-cols-[80px_280px_1fr] md:items-start">
        {showNumber ? (
          <p className="text-[clamp(2.5rem,6vw,50px)] font-bold uppercase leading-[1.4] tracking-[-1px] text-text-headline">
            {order}
          </p>
        ) : (
          <div />
        )}
        {image ? (
          <div className="overflow-hidden rounded-[var(--radius-lg)]">
            <MediaImage asset={image} className="aspect-square w-full object-cover" />
          </div>
        ) : (
          <div className="aspect-square rounded-[var(--radius-lg)] bg-[#f3efe8]" />
        )}
        <div>
          <h3 className="text-[clamp(1.5rem,4vw,50px)] font-bold uppercase leading-[1.4] tracking-[-1px] text-text-headline">
            {service.title}
          </h3>
          <p className="mt-4 text-base leading-[1.4] tracking-[-0.4px] text-text-body">
            {service.presentation.description}
          </p>
        </div>
      </div>
      <Divider className="mt-8" />
    </article>
  );
}

export function FeatureImageSection({
  section,
  fallback,
}: {
  section: ContentSection;
  fallback?: MediaAsset;
}) {
  const image = section.media?.[0]?.media ?? fallback;
  if (!image) {
    return null;
  }

  return (
    <section className={`${pageX} py-[var(--spacing-section-sm)]`}>
      <div className="mx-auto max-w-[var(--width-content-max)] overflow-hidden rounded-[var(--radius-lg)]">
        <MediaImage
          asset={image}
          className="aspect-[3027/1896] w-full object-cover"
          sizes="(max-width: 768px) 100vw, 1280px"
        />
      </div>
    </section>
  );
}

export function HomePageContent({ home }: { home: HomePagePayload }) {
  const sections = home.sections;
  const hero = findSection(sections, "hero");
  const whoWeAre = findSection(sections, "who-we-are");
  const carousel = findSection(sections, "carousel");
  const whatWeDo = findSection(sections, "what-we-do");
  const featureImage = findSection(sections, "feature-image");
  const workWithUs = findSection(sections, "work-with-us");
  const services = [...home.services].sort(
    (a, b) =>
      (a.presentation.displayOrder ?? 0) - (b.presentation.displayOrder ?? 0),
  );

  return (
    <main>
      <HomeHero
        heroSection={hero}
        carouselSection={carousel}
        promotion={home.promotion}
      />
      {whoWeAre ? <ContentBlockSection section={whoWeAre} /> : null}
      {carousel ? <ImageCarouselSection section={carousel} /> : null}
      {whatWeDo ? <WhatWeDoTitle section={whatWeDo} /> : null}
      <section className={pageX}>
        <div className="mx-auto max-w-[var(--width-content-max)]">
          {services.map((service) => (
            <ServiceListItem key={service.id} service={service} />
          ))}
        </div>
      </section>
      {featureImage ? (
        <FeatureImageSection
          section={featureImage}
          fallback={services[1]?.presentation.image ?? undefined}
        />
      ) : null}
      {workWithUs ? <ContentBlockSection section={workWithUs} /> : null}
    </main>
  );
}
