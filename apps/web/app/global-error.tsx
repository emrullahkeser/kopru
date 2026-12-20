"use client";

import "./globals.css";

import { HataIcerigi } from "@/components/ortak/hata-icerigi";
import { METIN } from "@/lib/metinler";

/** Kök yerleşim de çalışmazsa gösterilir; bu yüzden kendi html ve body öğesi vardır. */
export default function KokHata({ reset }: { error: Error; reset: () => void }) {
  return (
    <html lang="tr">
      <body>
        <title>KÖPRÜ</title>
        <main id="icerik" className="mx-auto max-w-md px-4 py-16">
          <HataIcerigi metin={METIN.hataGenel} yeniden={reset} />
        </main>
      </body>
    </html>
  );
}
