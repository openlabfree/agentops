import Link from "next/link";
import { getHomePage, getSiteLayout } from "@/lib/api";
import { HomePageView } from "@/components/home/HomePageView";
import { ErrorBanner } from "@/components/ui/primitives";

export default async function HomePage() {
  try {
    const [layout, home] = await Promise.all([getSiteLayout(), getHomePage()]);
    return <HomePageView layout={layout} home={home} />;
  } catch {
    return (
      <div className="min-h-screen bg-background-primary pt-24">
        <ErrorBanner
          message="We couldn't load the homepage right now. Please try again in a moment."
          action={
            <Link
              href="/"
              className="text-sm font-bold uppercase tracking-[0.28px] text-text-body underline"
            >
              Retry
            </Link>
          }
        />
      </div>
    );
  }
}
