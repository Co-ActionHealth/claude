import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Identity Opportunity Intelligence Engine",
  description: "Market intelligence for identity-driven creator and athlete ventures.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-ink text-zinc-200 antialiased">{children}</body>
    </html>
  );
}
