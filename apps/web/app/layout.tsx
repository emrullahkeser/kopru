import "./globals.css";

import type { Metadata } from "next";
import { headers } from "next/headers";
import type { ReactNode } from "react";

import { NonceAyarla } from "@/components/ortak/nonce-ayarla";
import { METIN } from "@/lib/metinler";

export const metadata: Metadata = {
  title: { default: "KÖPRÜ", template: "%s | KÖPRÜ" },
  robots: { index: false, follow: false },
};

export default async function KokYerlesim({ children }: { children: ReactNode }) {
  // Başlık okumak bütün sayfaları istek anında üretir; CSP nonce'u için gereklidir.
  const nonce = (await headers()).get("x-nonce") ?? "";
  return (
    <html lang="tr">
      <body>
        <a
          href="#icerik"
          className="sr-only z-50 rounded-md bg-card px-4 py-3 font-semibold text-foreground focus:not-sr-only focus:fixed focus:top-3 focus:left-3"
        >
          {METIN.icerigeGec}
        </a>
        <NonceAyarla nonce={nonce} />
        {children}
      </body>
    </html>
  );
}
