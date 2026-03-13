import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Event Logistics Swarm",
  description: "Multi-agent AI orchestration for large-scale technical events",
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
        <link
          href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=Fira+Code:wght@300;400;500&family=Syne:wght@400;600;700;800&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="font-body bg-bg-base text-text-primary antialiased">
        {children}
      </body>
    </html>
  );
}
