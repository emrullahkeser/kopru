"use client";

import { Button } from "@/components/ui/button";
import { METIN } from "@/lib/metinler";

/** Hata ayrıntısı ekrana yazılmaz; görüşme verisi içerebilir. */
export function HataIcerigi({ metin, yeniden }: { metin: string; yeniden: () => void }) {
  return (
    <div role="alert" className="flex flex-col items-start gap-4">
      <h1 className="text-3xl font-semibold">{METIN.hataBaslik}</h1>
      <p className="text-lg text-muted-foreground">{metin}</p>
      <Button onClick={yeniden}>{METIN.yenidenDene}</Button>
    </div>
  );
}
