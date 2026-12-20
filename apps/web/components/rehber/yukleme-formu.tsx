"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";

import { Alan, Girdi, HataKutusu, Secim } from "@/components/ortak/panel";
import { Button } from "@/components/ui/button";
import type { OgrenciSatiri } from "@/lib/api-tipleri";
import { gonder } from "@/lib/istek";
import { METIN } from "@/lib/metinler";

interface Props {
  ogrenciler: OgrenciSatiri[];
  secili: string;
  demo: boolean;
}

export function YuklemeFormu({ ogrenciler, secili, demo }: Props) {
  const router = useRouter();
  const [hata, setHata] = useState<string | null>(null);
  const [bekliyor, setBekliyor] = useState(false);

  async function yukle(olay: FormEvent<HTMLFormElement>) {
    olay.preventDefault();
    const form = new FormData(olay.currentTarget);
    setBekliyor(true);
    setHata(null);
    try {
      const { gorusme_id } = await gonder<{ gorusme_id: number }>("/rehber/gorusmeler", form);
      router.push(`/rehber/gorusmeler/${gorusme_id}`);
    } catch (e) {
      setHata(e instanceof Error ? e.message : METIN.hataGenel);
      setBekliyor(false);
    }
  }

  return (
    <form onSubmit={yukle} className="flex max-w-xl flex-col gap-5 p-4">
      <Alan id="ogrenci_id" etiket="Öğrenci">
        <Secim id="ogrenci_id" name="ogrenci_id" defaultValue={secili} required>
          <option value="">Öğrenci seçin</option>
          {ogrenciler.map((o) => (
            <option key={o.id} value={o.id}>
              {o.ad} ({o.sinif})
            </option>
          ))}
        </Secim>
      </Alan>
      <Alan
        id="ses"
        etiket="Ses kaydı"
        yardim={
          demo
            ? "Demo sesleri data/demo-sesler klasöründedir. WAV, MP3 veya M4A."
            : "WAV, MP3 veya M4A. Ses yalnızca bu bilgisayarda işlenir ve saklanmaz."
        }
      >
        <Girdi id="ses" name="ses" type="file" accept="audio/*,.wav,.mp3,.m4a" required aria-describedby="ses-yardim" />
      </Alan>
      {!demo && (
        <Alan
          id="notr_acilis_sn"
          etiket="Günlük sohbetle geçen ilk bölüm (saniye)"
          yardim="Öğrencinin olağan konuşması bu bölümden öğrenilir."
        >
          <Girdi id="notr_acilis_sn" name="notr_acilis_sn" type="number" min={0} max={600} defaultValue={60} required />
        </Alan>
      )}
      <HataKutusu metin={hata} />
      <div role="status" className="flex flex-wrap items-center gap-4">
        <Button type="submit" disabled={bekliyor}>
          {bekliyor ? "İşleniyor" : "Yükle ve işle"}
        </Button>
        {bekliyor && <span>Kayıt yazıya çevriliyor ve inceleniyor. Sayfayı kapatmayın.</span>}
      </div>
    </form>
  );
}
