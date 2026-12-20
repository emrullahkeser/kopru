"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition, type ComponentProps } from "react";

import { HataKutusu } from "@/components/ortak/panel";
import { Button } from "@/components/ui/button";
import { gonder } from "@/lib/istek";
import { METIN } from "@/lib/metinler";

interface Props {
  yol: string;
  variant?: ComponentProps<typeof Button>["variant"];
  children: string;
}

/** Tek istek gönderip sayfayı tazeleyen düğme. */
export function EylemDugmesi({ yol, variant = "outline", children }: Props) {
  const router = useRouter();
  const [bekliyor, setBekliyor] = useState(false);
  const [tazeleniyor, tazele] = useTransition();
  const [hata, setHata] = useState<string | null>(null);

  async function calistir() {
    setBekliyor(true);
    setHata(null);
    try {
      await gonder(yol);
    } catch (e) {
      setHata(e instanceof Error ? e.message : METIN.hataGenel);
    }
    setBekliyor(false);
    tazele(() => router.refresh());
  }

  return (
    <div className="flex flex-col items-start gap-2">
      <Button variant={variant} onClick={calistir} disabled={bekliyor || tazeleniyor}>
        {children}
      </Button>
      <HataKutusu metin={hata} />
    </div>
  );
}
