"use client";

import { HataIcerigi } from "@/components/ortak/hata-icerigi";
import { METIN } from "@/lib/metinler";

export default function Hata({ reset }: { error: Error; reset: () => void }) {
  return (
    <main id="icerik" tabIndex={-1} className="mx-auto max-w-md px-4 py-16">
      <HataIcerigi metin={METIN.hataGenel} yeniden={reset} />
    </main>
  );
}
