"use client";

import { useState, type FormEvent } from "react";

import { Alan, Girdi, HataKutusu } from "@/components/ortak/panel";
import { Button } from "@/components/ui/button";
import type { Ben } from "@/lib/api-tipleri";
import { gonder } from "@/lib/istek";
import { BASLANGIC_YOLU } from "@/lib/menu";
import { METIN } from "@/lib/metinler";

export function GirisFormu() {
  const [hata, setHata] = useState<string | null>(null);
  const [bekliyor, setBekliyor] = useState(false);

  async function gir(olay: FormEvent<HTMLFormElement>) {
    olay.preventDefault();
    const form = new FormData(olay.currentTarget);
    setBekliyor(true);
    setHata(null);
    try {
      const ben = await gonder<Ben>("/auth/giris", {
        kullanici_adi: form.get("kullanici_adi"),
        parola: form.get("parola"),
      });
      // Tam sayfa geçişi: önceki oturumun önbelleğe alınmış ekranı kalmaz.
      window.location.assign(BASLANGIC_YOLU[ben.rol]);
    } catch (e) {
      setHata(e instanceof Error ? e.message : METIN.hataGenel);
      setBekliyor(false);
    }
  }

  return (
    <form method="post" onSubmit={gir} className="flex flex-col gap-5 border-t pt-6">
      <Alan id="kullanici_adi" etiket="Kullanıcı adı">
        <Girdi id="kullanici_adi" name="kullanici_adi" placeholder=" " autoComplete="username" autoCapitalize="none" required maxLength={64} />
      </Alan>
      <Alan id="parola" etiket="Parola">
        <Girdi id="parola" name="parola" type="password" placeholder=" " autoComplete="current-password" required maxLength={128} />
      </Alan>
      <HataKutusu metin={hata} />
      <Button type="submit" disabled={bekliyor}>
        {bekliyor ? "Giriş yapılıyor" : "Giriş yap"}
      </Button>
    </form>
  );
}
