import type { Metadata } from "next";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import "@fontsource-variable/inter";
import "@fontsource/jetbrains-mono/400.css";
import "./globals.css";

const faviconVersion = createHash("sha256")
  .update(readFileSync(join(process.cwd(), "public", "favicon.svg")))
  .digest("hex")
  .slice(0, 12);

export const metadata: Metadata = {
  title: "Serenith — Discover the connection. Protect the discovery.",
  description:
    "Private matching for Big Pharma and biotech, with expansion to insurance and banking. Explore encrypted semantic matching, proof of existence, and confidential collaboration with Serenith.",
  icons: {
    icon: {
      url: `/favicon.svg?v=${faviconVersion}`,
      type: "image/svg+xml",
      sizes: "any",
    },
  },
  openGraph: {
    title: "Serenith — Breakthroughs without exposure.",
    description:
      "Private connections for R&D partnering, insurance fraud investigation and banking AML. Your source data stays with you.",
    type: "website",
    locale: "en_US",
  },
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
