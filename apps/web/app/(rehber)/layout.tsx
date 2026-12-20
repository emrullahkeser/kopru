import type { ReactNode } from "react";

import { menuHazirla } from "@/components/ortak/menu-hazirla";
import { RehberKabuk } from "@/components/rehber/rehber-kabuk";
import { BASLANGIC_YOLU } from "@/lib/menu";
import { rolIste } from "@/lib/sunucu-api";

export default async function RehberYerlesimi({ children }: { children: ReactNode }) {
  const ben = await rolIste("rehber");
  return (
    <RehberKabuk ogeler={menuHazirla("rehber")} baslangic={BASLANGIC_YOLU.rehber} ben={ben}>
      {children}
    </RehberKabuk>
  );
}
