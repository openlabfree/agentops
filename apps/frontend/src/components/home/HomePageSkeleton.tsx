const pageX =
  "px-[var(--spacing-page-x-mobile)] md:px-[var(--spacing-page-x-tablet)] lg:px-[var(--spacing-page-x-desktop)]";

function Block({ className = "" }: { className?: string }) {
  return <div className={`animate-pulse rounded-[var(--radius-md)] bg-[#ece8e1] ${className}`} />;
}

export function HomePageSkeleton() {
  return (
    <main aria-busy="true" aria-label="Loading home page">
      <div className={`${pageX} pt-10 md:pt-14`}>
        <Block className="mx-auto h-[320px] max-w-[var(--width-content-max)] md:h-[570px]" />
      </div>
      <div className={`${pageX} py-[var(--spacing-section-sm)]`}>
        <div className="mx-auto flex max-w-[720px] flex-col items-center gap-4">
          <Block className="h-4 w-28" />
          <Block className="h-10 w-full" />
          <Block className="h-10 w-24" />
        </div>
      </div>
      <div className={`${pageX} pb-[var(--spacing-section-sm)]`}>
        <div className="flex gap-5 overflow-hidden">
          {Array.from({ length: 5 }).map((_, index) => (
            <Block key={index} className="h-[300px] w-[300px] shrink-0" />
          ))}
        </div>
      </div>
    </main>
  );
}
