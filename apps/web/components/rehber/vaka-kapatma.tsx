"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";

import { Alan, CokSatir, HataKutusu } from "@/components/ortak/panel";
import { Button } from "@/components/ui/button";
import { gonder } from "@/lib/istek";
import { METIN } from "@/lib/metinler";

export function VakaKapatma({ ogrenciId }: { ogrenciId: number }) {
  const router = useRouter();
  const [hata, setHata] = useState<string | null>(null);

  async function kapat(olay: FormEvent<HTMLFormElement>) {
    olay.preventDefault();
    const gerekce = new FormData(olay.currentTarget).get("gerekce");
    try {
      await gonder(`/rehber/ogrenciler/${ogrenciId}/acil-vaka/kapat`, { gerekce });
      router.refresh();
    } catch (e) {
      setHata(e instanceof Error ? e.message : METIN.hataGenel);
    }
  }

  return (
    <details className="border-t pt-4">
      <summary className="cursor-pointer font-semibold">Acil vakayı kapat</summary>
      <form onSubmit={kapat} className="mt-4 flex max-w-xl flex-col gap-4">
        <Alan id="gerekce" etiket="Ne yapıldı?" yardim="En az 10 karakter. Öğrencinin sözlerini veya kişi adlarını yazmayın.">
          <CokSatir id="gerekce" name="gerekce" rows={3} minLength={10} maxLength={500} required placeholder=" " />
        </Alan>
        <HataKutusu metin={hata} />
        <Button type="submit" variant="outline" className="self-start">
          Vakayı kapat
        </Button>
      </form>
    </details>
  );
}
