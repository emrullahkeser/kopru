import type { ReactNode } from "react";

import { menuHazirla } from "@/components/ortak/menu-hazirla";
import { RehberKabuk } from "@/components/rehber/rehber-kabuk";
import { BASLANGIC_YOLU } from "@/lib/menu";

export default function RehberYerlesimi({ children }: { children: ReactNode }) {
  return (
    <RehberKabuk ogeler={menuHazirla("rehber")} baslangic={BASLANGIC_YOLU.rehber}>
      {children}
    </RehberKabuk>
  );
}
