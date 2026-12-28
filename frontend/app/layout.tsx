import type { Metadata } from "next";
import { Inter, Montserrat } from "next/font/google";
import SiteFooter from "@/components/layout/SiteFooter";
import PageMap from "@/components/layout/PageMap";
import PreviewBanner from "@/components/layout/PreviewBanner";
import ScrollReveal from "@/components/layout/ScrollReveal";
import { SideTab } from "@/components/universities/UniversityCtas";
import SiteHeader from "@/components/layout/SiteHeader";
import VisualEditingInit from "@/components/layout/VisualEditingInit";
import { Analytics } from "@vercel/analytics/next";
import "./globals.css";

// Brand Kit v1.0: Montserrat for headlines, Inter for body and UI.
const montserrat = Montserrat({ subsets: ["latin"], weight: ["600", "700", "800"], variable: "--font-montserrat", display: "swap" });
const inter = Inter({ subsets: ["latin"], weight: ["400", "500", "600", "700"], variable: "--font-inter", display: "swap" });

export const metadata: Metadata = {
  title: "Universta",
  description: "Find the field that fits you",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${montserrat.variable} ${inter.variable}`} suppressHydrationWarning>
      {/* suppressHydrationWarning: browser extensions add attributes to <html>/<body> before React loads (not a bug in the page) */}
      <body suppressHydrationWarning>
        <SiteHeader />
        {children}
        <SiteFooter />
        <SideTab />
        <ScrollReveal />
        <VisualEditingInit />
        <PreviewBanner />
        <Analytics />
        {(process.env.NODE_ENV === "development" || process.env.NEXT_PUBLIC_PAGE_MAP === "1") && <PageMap />}
      </body>
    </html>
  );
}
