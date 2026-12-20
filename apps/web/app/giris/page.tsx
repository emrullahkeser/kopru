import type { Metadata } from "next";

import { GirisFormu } from "@/components/giris/giris-formu";
import { TekMesaj } from "@/components/ortak/tek-mesaj";
import { METIN } from "@/lib/metinler";

export const metadata: Metadata = { title: METIN.girisBaslik };

export default function GirisSayfasi() {
  return (
    <TekMesaj baslik={METIN.girisBaslik} metin={METIN.girisAciklama}>
      <GirisFormu />
    </TekMesaj>
  );
}
