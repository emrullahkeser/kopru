"use client";

import { useRouter } from "next/navigation";
import { useState, type FormEvent } from "react";

import { Alan, CokSatir, HataKutusu, Secim } from "@/components/ortak/panel";
import { Button } from "@/components/ui/button";
import type { OgrenciSatiri, VeliTalebi } from "@/lib/api-tipleri";
import { gonder } from "@/lib/istek";
import { METIN } from "@/lib/metinler";

const ileti = (e: unknown) => (e instanceof Error ? e.message : METIN.hataGenel);

export function TalepFormu({ ogrenciler }: { ogrenciler: OgrenciSatiri[] }) {
  const router = useRouter();
  const [hata, setHata] = useState<string | null>(null);

  async function hazirla(olay: FormEvent<HTMLFormElement>) {
    olay.preventDefault();
    const form = new FormData(olay.currentTarget);
    setHata(null);
    try {
      await gonder("/rehber/veli-talepleri", {
        ogrenci_id: Number(form.get("ogrenci_id")),
        destek_turu: form.get("destek_turu"),
        onerilen_adim: form.get("onerilen_adim"),
      });
      router.refresh();
    } catch (e) {
      setHata(ileti(e));
    }
  }

  return (
    <form onSubmit={hazirla} className="flex flex-col gap-4 p-4">
      <div className="grid gap-4 md:grid-cols-3">
        <Alan id="ogrenci_id" etiket="Öğrenci">
          <Secim id="ogrenci_id" name="ogrenci_id" required defaultValue="">
            <option value="">Öğrenci seçin</option>
            {ogrenciler.map((o) => (
              <option key={o.id} value={o.id}>
                {o.ad}
              </option>
            ))}
          </Secim>
        </Alan>
        <Alan id="destek_turu" etiket="Konu">
          <Secim id="destek_turu" name="destek_turu">
            <option value="okula_uyum">Okula uyum</option>
            <option value="akran_iliskileri">Akran ilişkileri</option>
            <option value="ders_motivasyonu">Ders motivasyonu</option>
          </Secim>
        </Alan>
        <Alan id="onerilen_adim" etiket="Önerilen adım">
          <Secim id="onerilen_adim" name="onerilen_adim">
            <option value="gorusmeye_davet">Görüşmeye davet</option>
            <option value="evde_konusma">Evde konuşma önerisi</option>
            <option value="okul_etkinligi">Okul etkinliği</option>
          </Secim>
        </Alan>
      </div>
      <HataKutusu metin={hata} />
      <Button type="submit" className="self-start">
        Taslak hazırla
      </Button>
    </form>
  );
}

export function TalepOnayi({ talep }: { talep: VeliTalebi }) {
  const router = useRouter();
  const [hata, setHata] = useState<string | null>(null);
  const id = `metin-${talep.id}`;

  async function onayla(olay: FormEvent<HTMLFormElement>) {
    olay.preventDefault();
    const metin = new FormData(olay.currentTarget).get("metin");
    setHata(null);
    try {
      await gonder(`/rehber/veli-talepleri/${talep.id}/onayla`, { metin });
      router.refresh();
    } catch (e) {
      setHata(ileti(e));
    }
  }

  return (
    <form onSubmit={onayla} className="flex flex-col gap-4 p-4">
      <Alan id={id} etiket={`${talep.ogrenci_ad} için mesaj`} yardim="Siz onaylayana kadar veli bu mesajı görmez.">
        <CokSatir id={id} name="metin" rows={8} defaultValue={talep.metin} maxLength={1500} required />
      </Alan>
      {talep.acil_vaka_acik && (
        <HataKutusu metin="Bu öğrencinin açık bir acil vakası var. Mesaj gönderilemez; önce okulunuzun koruma sürecine danışın." />
      )}
      <HataKutusu metin={hata} />
      <Button type="submit" className="self-start" disabled={talep.acil_vaka_acik}>
        Onayla ve veliye gönder
      </Button>
    </form>
  );
}
