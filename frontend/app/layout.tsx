import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "RentRadar AI by Hermes",
  description:
    "The AI second opinion for renting in Bengaluru, using the Hermes identity attributed to Nous Research."
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
