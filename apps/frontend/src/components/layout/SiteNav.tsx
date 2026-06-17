"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { hrefFromTarget } from "@/lib/navigation";
import type { NavigationItem, SiteLayout } from "@/lib/types";

type SiteNavProps = {
  layout: SiteLayout;
};

function NavLink({
  item,
  active,
  onNavigate,
}: {
  item: NavigationItem;
  active: boolean;
  onNavigate?: () => void;
}) {
  const href = hrefFromTarget(item.target);
  return (
    <Link
      href={href}
      onClick={onNavigate}
      className={[
        "text-sm font-bold uppercase tracking-[0.28px] text-text-body",
        active ? "underline underline-offset-4" : "",
      ].join(" ")}
    >
      {item.label}
    </Link>
  );
}

export function SiteNav({ layout }: SiteNavProps) {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const brand = layout.logo?.tradeName ?? layout.business.tradeName;
  const homeHref = layout.logo?.homeRoute ?? "/";
  const items = [...layout.navigation].sort(
    (a, b) => a.displayOrder - b.displayOrder,
  );

  return (
    <header className="sticky top-0 z-50 border-b border-border-divider bg-background-primary">
      <div className="mx-auto flex h-[var(--spacing-nav-mobile)] max-w-[var(--width-content-max)] items-center justify-between px-[var(--spacing-page-x-mobile)] md:h-[var(--spacing-nav-desktop)] md:px-[var(--spacing-page-x-tablet)] lg:px-[var(--spacing-page-x-desktop)]">
        <Link
          href={homeHref}
          className="font-display text-[30px] leading-[0.92] tracking-[-0.9px] text-text-headline"
        >
          {brand}
        </Link>

        <nav
          className="hidden items-center gap-10 md:flex"
          aria-label="Primary"
        >
          {items.map((item) => {
            const href = hrefFromTarget(item.target);
            const active = pathname === href;
            return <NavLink key={item.id} item={item} active={active} />;
          })}
        </nav>

        <button
          type="button"
          className="flex flex-col gap-1.5 md:hidden"
          aria-expanded={open}
          aria-controls="mobile-nav"
          aria-label={open ? "Close menu" : "Open menu"}
          onClick={() => setOpen((value) => !value)}
        >
          <span className="block h-0.5 w-6 bg-text-headline" />
          <span className="block h-0.5 w-6 bg-text-headline" />
          <span className="block h-0.5 w-6 bg-text-headline" />
        </button>
      </div>

      {open ? (
        <nav
          id="mobile-nav"
          className="border-t border-border-divider bg-background-primary px-[var(--spacing-page-x-mobile)] py-6 md:hidden"
          aria-label="Mobile primary"
        >
          <ul className="flex flex-col gap-6">
            {items.map((item) => {
              const href = hrefFromTarget(item.target);
              const active = pathname === href;
              return (
                <li key={item.id}>
                  <NavLink
                    item={item}
                    active={active}
                    onNavigate={() => setOpen(false)}
                  />
                </li>
              );
            })}
          </ul>
        </nav>
      ) : null}
    </header>
  );
}
