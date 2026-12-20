import type { ReactNode } from "react";

import { DemoSeridi } from "@/components/ortak/demo-seridi";
import { Hesap } from "@/components/ortak/hesap";
import { Marka } from "@/components/ortak/marka";
import type { HazirMenuOgesi } from "@/components/ortak/menu-hazirla";
import { MenuListesi } from "@/components/ortak/menu-listesi";
import { MenuPenceresi } from "@/components/ortak/menu-penceresi";
import type { Ben } from "@/lib/api-tipleri";

interface Props {
  ogeler: HazirMenuOgesi[];
  baslangic: string;
  ben: Ben;
  children: ReactNode;
}

/** Rehber yerleşimi: koyu sol menü, geniş çalışma alanı. */
export function RehberKabuk({ ogeler, baslangic, ben, children }: Props) {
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
        {ben.demo_modu && <DemoSeridi />}
        <div className="flex justify-end border-b bg-card px-4 py-2 lg:px-8">
          <Hesap ad={ben.ad} />
        </div>
        <main id="icerik" tabIndex={-1} className="px-4 py-6 lg:px-8">
          {children}
        </main>
      </div>
    </div>
  );
}
