import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "StylAI",
  description: "AI-powered personal stylist"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
