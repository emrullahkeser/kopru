import type { ReactNode } from "react";

import { Marka } from "@/components/ortak/marka";
import type { HazirMenuOgesi } from "@/components/ortak/menu-hazirla";
import { MenuListesi } from "@/components/ortak/menu-listesi";
import { MenuPenceresi } from "@/components/ortak/menu-penceresi";

interface Props {
  ogeler: HazirMenuOgesi[];
  baslangic: string;
  children: ReactNode;
  altBilgi?: ReactNode;
}

/** Öğrenci ve veli yerleşimi: önce 375 px, tek sütun; geniş ekranda menü solda durur. */
export function PortalKabuk({ ogeler, baslangic, children, altBilgi }: Props) {
  return (
    <div className="mx-auto flex min-h-dvh max-w-5xl flex-col">
      <header className="flex items-center justify-between gap-4 border-b px-4 py-3 md:px-8">
        <div className="text-primary">
          <Marka yol={baslangic} />
        </div>
        <div className="md:hidden">
          <MenuPenceresi ogeler={ogeler} />
        </div>
      </header>
      <div className="grid flex-1 md:grid-cols-[16rem_minmax(0,1fr)]">
        <div className="hidden py-8 pl-5 md:block">
          <MenuListesi ogeler={ogeler} />
        </div>
        <div className="flex min-w-0 flex-col gap-8 px-4 py-8 md:px-8">
          <main id="icerik" tabIndex={-1} className="flex-1">
            {children}
          </main>
          {altBilgi && <footer>{altBilgi}</footer>}
        </div>
      </div>
    </div>
  );
}
