import type { ReactNode } from "react";

import { Marka } from "@/components/ortak/marka";
import type { HazirMenuOgesi } from "@/components/ortak/menu-hazirla";
import { MenuListesi } from "@/components/ortak/menu-listesi";
import { MenuPenceresi } from "@/components/ortak/menu-penceresi";

interface Props {
  ogeler: HazirMenuOgesi[];
  baslangic: string;
  children: ReactNode;
}

/** Rehber yerleşimi: koyu sol menü, geniş çalışma alanı. */
export function RehberKabuk({ ogeler, baslangic, children }: Props) {
  return (
    <div className="min-h-dvh lg:grid lg:grid-cols-[18rem_minmax(0,1fr)]">
      <div className="koyu-yuzey sticky top-0 hidden h-dvh flex-col gap-8 overflow-y-auto px-4 py-6 lg:flex">
        <div className="px-3">
          <Marka yol={baslangic} />
        </div>
        <MenuListesi ogeler={ogeler} />
      </div>
      <div className="min-w-0">
        <header className="koyu-yuzey flex items-center justify-between gap-4 px-4 py-3 lg:hidden">
          <Marka yol={baslangic} />
          <MenuPenceresi ogeler={ogeler} />
        </header>
        <main id="icerik" tabIndex={-1} className="mx-auto max-w-6xl px-4 py-8 lg:px-10 lg:py-10">
          {children}
        </main>
      </div>
    </div>
  );
}
