import type { Metadata, Viewport } from "next";
import { GeistSans } from "geist/font/sans";
import { GeistMono } from "geist/font/mono";
import { Analytics } from "@vercel/analytics/next";
import { THEME_SCRIPT } from "@/lib/theme";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: "Opscend — know why the deploy broke", template: "%s · Opscend" },
  description:
    "Open-source, self-hosted deploy investigator. One timeline for Vercel, Railway, Render, Fly.io, Netlify, Cloudflare, AWS and GitHub, and a read-only AI that names the commit that broke it — with evidence.",
};

export const viewport: Viewport = {
  themeColor: "#0f0f0e",
  colorScheme: "dark light",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    // The theme script may set data-theme before React hydrates.
    <html lang="en" className={`${GeistSans.variable} ${GeistMono.variable} h-full antialiased`} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
      </head>
      <body className="min-h-full">
        {children}
        <Analytics />
      </body>
    </html>
  );
}
