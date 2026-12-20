import type { ReactNode } from "react";

import { menuHazirla } from "@/components/ortak/menu-hazirla";
import { PortalKabuk } from "@/components/ortak/portal-kabuk";
import { YardimNotu } from "@/components/ortak/yardim-notu";
import { BASLANGIC_YOLU } from "@/lib/menu";
import { METIN } from "@/lib/metinler";
import { rolIste } from "@/lib/sunucu-api";

export default async function VeliYerlesimi({ children }: { children: ReactNode }) {
  const ben = await rolIste("veli");
  return (
    <PortalKabuk
      ogeler={menuHazirla("veli")}
      baslangic={BASLANGIC_YOLU.veli}
      ben={ben}
      altBilgi={<YardimNotu metin={METIN.veliYardim} />}
    >
      {children}
    </PortalKabuk>
  );
}
