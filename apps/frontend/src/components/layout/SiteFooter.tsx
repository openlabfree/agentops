import Link from "next/link";
import { hrefFromTarget } from "@/lib/navigation";
import type { Footer } from "@/lib/types";
import { MediaImage } from "@/components/ui/MediaImage";

type SiteFooterProps = {
  footer: Footer;
};

export function SiteFooter({ footer }: SiteFooterProps) {
  const contactHref = hrefFromTarget(footer.contactLink);

  return (
    <footer className="mt-[var(--spacing-section-sm)]">
      <div className="relative overflow-hidden rounded-t-[var(--radius-lg)] px-[var(--spacing-page-x-mobile)] pt-[400px] md:px-[var(--spacing-page-x-tablet)] lg:px-[var(--spacing-page-x-desktop)]">
        <div className="absolute inset-0">
          <MediaImage
            asset={footer.backgroundImage}
            fill
            className="object-cover"
            sizes="100vw"
          />
          <div className="absolute inset-0 bg-gradient-to-b from-transparent to-[var(--color-overlay-footer-end)]" />
        </div>

        <div className="relative z-10 pb-12">
          <p className="font-display text-[clamp(4rem,12vw,117px)] leading-[0.92] tracking-[-3.5px] text-text-on-dark">
            {footer.monogram}
          </p>
          <div className="mt-8 flex flex-col gap-4 text-2xl font-medium tracking-[-0.24px] text-text-on-dark md:flex-row md:items-center md:justify-between">
            <p>{footer.location.displayLabel}</p>
            {footer.contactLink.type === "external_url" ? (
              <a href={contactHref} className="underline-offset-4 hover:underline">
                Contact
              </a>
            ) : (
              <Link href={contactHref} className="underline-offset-4 hover:underline">
                Contact
              </Link>
            )}
          </div>
        </div>
      </div>
    </footer>
  );
}
