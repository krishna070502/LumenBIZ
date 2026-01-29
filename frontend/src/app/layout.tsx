import type { Metadata } from "next";
import "@/styles/globals.css";
import "@/styles/components.css";

export const metadata: Metadata = {
  title: "LumenBiz - AI Business Advisor",
  description: "Multi-agent AI platform for business guidance in India. Get expert advice on legal, tax, finance, and more.",
  keywords: ["business advisor", "startup India", "GST registration", "company formation", "AI consultant"],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet" />
      </head>
      <body>
        {children}
      </body>
    </html>
  );
}
