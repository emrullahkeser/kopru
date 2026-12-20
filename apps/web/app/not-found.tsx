import type { Metadata } from "next";
import Link from "next/link";

import { TekMesaj } from "@/components/ortak/tek-mesaj";
import { Button } from "@/components/ui/button";
import { METIN } from "@/lib/metinler";

export const metadata: Metadata = { title: METIN.bulunamadiBaslik };

export default function Bulunamadi() {
  return (
    <TekMesaj baslik={METIN.bulunamadiBaslik} metin={METIN.hataBulunamadi}>
      <Button asChild className="self-start">
        <Link href="/">{METIN.baslangicaDon}</Link>
      </Button>
    </TekMesaj>
  );
}
