"use client";

import { HataIcerigi } from "@/components/ortak/hata-icerigi";
import { METIN } from "@/lib/metinler";

export default function Hata({ reset }: { error: Error; reset: () => void }) {
  return <HataIcerigi metin={METIN.hataGenelOgrenci} yeniden={reset} />;
}
