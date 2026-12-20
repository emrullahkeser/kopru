import type { Metadata } from "next";

import { TekMesaj } from "@/components/ortak/tek-mesaj";
import { METIN } from "@/lib/metinler";

export const metadata: Metadata = { title: METIN.girisBaslik };

// Giriş formu POST /auth/giris ile birlikte gelir; çalışmayan form gösterilmez.
export default function GirisSayfasi() {
  return (
    <TekMesaj baslik={METIN.girisBaslik} metin={METIN.girisAciklama}>
      <p className="border-t pt-6 text-muted-foreground">{METIN.bolumHazirDegil}</p>
    </TekMesaj>
  );
}
