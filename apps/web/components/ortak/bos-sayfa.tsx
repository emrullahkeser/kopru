import type { ReactNode } from "react";

import type { Rol } from "@/lib/menu";
import { METIN } from "@/lib/metinler";
import { sayfaBilgisi } from "@/lib/sayfalar";

interface Props {
  rol: Rol;
  id: string;
  children?: ReactNode;
}

/** Verisi henüz bağlanmamış sayfa. Uydurma içerik veya "kayıt yok" iddiası göstermez. */
export function BosSayfa({ rol, id, children }: Props) {
  const { baslik, aciklama } = sayfaBilgisi(rol, id);
  return (
    <div className="flex flex-col gap-8">
      <header className="flex flex-col gap-2">
        <h1 className="text-3xl font-semibold text-balance">{baslik}</h1>
        <p className="max-w-prose text-lg text-muted-foreground">{aciklama}</p>
      </header>
      {children}
      <p className="max-w-prose border-t pt-6 text-muted-foreground">{METIN.bolumHazirDegil}</p>
    </div>
  );
}
