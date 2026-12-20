"use client";

import { Menu } from "lucide-react";
import { useRef, useState } from "react";

import type { HazirMenuOgesi } from "@/components/ortak/menu-hazirla";
import { MenuListesi } from "@/components/ortak/menu-listesi";
import { Button } from "@/components/ui/button";
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetTrigger } from "@/components/ui/sheet";
import { METIN } from "@/lib/metinler";

/** Dar ekranda soldan açılan menü. */
export function MenuPenceresi({ ogeler }: { ogeler: HazirMenuOgesi[] }) {
  const [acik, setAcik] = useState(false);
  const baslik = useRef<HTMLHeadingElement>(null);

  return (
    <Sheet open={acik} onOpenChange={setAcik}>
      <SheetTrigger asChild>
        <Button variant="outline">
          <Menu aria-hidden />
          {METIN.menu}
        </Button>
      </SheetTrigger>
      <SheetContent
        side="left"
        aria-describedby={undefined}
        onOpenAutoFocus={(olay) => {
          olay.preventDefault();
          baslik.current?.focus();
        }}
      >
        <SheetHeader>
          <SheetTitle ref={baslik} tabIndex={-1}>
            {METIN.menu}
          </SheetTitle>
        </SheetHeader>
        <div className="overflow-y-auto px-3 pb-6">
          <MenuListesi ogeler={ogeler} gezinince={() => setAcik(false)} />
        </div>
      </SheetContent>
    </Sheet>
  );
}
