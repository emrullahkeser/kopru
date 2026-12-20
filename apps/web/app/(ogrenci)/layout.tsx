import type { ReactNode } from "react";

import { menuHazirla } from "@/components/ortak/menu-hazirla";
import { PortalKabuk } from "@/components/ortak/portal-kabuk";
import { BASLANGIC_YOLU } from "@/lib/menu";
import { rolIste } from "@/lib/sunucu-api";

export default async function OgrenciYerlesimi({ children }: { children: ReactNode }) {
  // "Ölçeklerim" yalnızca atanmış form varsa görünür; koşul API'ye bağlanınca verilecek (P2b-2).
  const ben = await rolIste("ogrenci");
  return (
    <PortalKabuk ogeler={menuHazirla("ogrenci")} baslangic={BASLANGIC_YOLU.ogrenci} ben={ben}>
      {children}
    </PortalKabuk>
  );
}
