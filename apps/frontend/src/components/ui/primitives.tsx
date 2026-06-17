import Link from "next/link";
import type { ReactNode } from "react";
import { hrefFromTarget } from "@/lib/navigation";
import type { NavigationTarget } from "@/lib/types";

type ButtonProps = {
  label: string;
  target: NavigationTarget;
  className?: string;
};

export function Button({ label, target, className = "" }: ButtonProps) {
  const href = hrefFromTarget(target);
  const isExternal = target.type === "external_url";
  const classNames = [
    "inline-flex items-center gap-2 rounded-[var(--radius-sm)] bg-accent-primary px-3 pt-2 pb-1.5",
    "text-sm font-bold uppercase tracking-[0.28px] text-text-body",
    className,
  ].join(" ");

  const content = (
    <>
      <span aria-hidden className="size-1 rounded-full bg-text-body" />
      {label}
    </>
  );

  if (isExternal) {
    return (
      <a href={href} className={classNames} rel="noreferrer" target="_blank">
        {content}
      </a>
    );
  }

  return (
    <Link href={href} className={classNames}>
      {content}
    </Link>
  );
}

export function Divider({ className = "" }: { className?: string }) {
  return (
    <hr
      className={`border-0 border-t border-border-divider ${className}`}
      aria-hidden
    />
  );
}

export function ErrorBanner({
  message,
  action,
}: {
  message: string;
  action?: ReactNode;
}) {
  return (
    <div
      role="alert"
      className="mx-auto max-w-[var(--width-content-max)] px-[var(--spacing-page-x-mobile)] py-4 md:px-[var(--spacing-page-x-tablet)] lg:px-[var(--spacing-page-x-desktop)]"
    >
      <div className="rounded-[var(--radius-md)] border border-border-divider bg-background-primary p-4 text-text-body">
        <p className="text-base">{message}</p>
        {action ? <div className="mt-3">{action}</div> : null}
      </div>
    </div>
  );
}
