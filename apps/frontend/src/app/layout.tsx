import type { Metadata } from "next";
import { Caprasimo, Outfit } from "next/font/google";
import "./globals.css";

const caprasimo = Caprasimo({
  weight: "400",
  subsets: ["latin"],
  variable: "--font-caprasimo",
});

const outfit = Outfit({
  subsets: ["latin"],
  variable: "--font-outfit",
});

export const metadata: Metadata = {
  title: "Our Blooms® — Sweet Flower Shop",
  description:
    "Seasonal floral arrangements and installations in Miami, FL.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={`${caprasimo.variable} ${outfit.variable} antialiased`}>
        {children}
      </body>
    </html>
  );
}
