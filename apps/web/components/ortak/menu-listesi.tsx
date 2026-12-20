"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import type { HazirMenuOgesi } from "@/components/ortak/menu-hazirla";
import { yolEslesir } from "@/lib/etkin-yol";
import { METIN } from "@/lib/metinler";

interface Props {
  ogeler: HazirMenuOgesi[];
  gezinince?: () => void;
}

export function MenuListesi({ ogeler, gezinince }: Props) {
  const yol = usePathname();

  return (
    <nav aria-label={METIN.menu}>
      <ul className="flex flex-col gap-2">
        {ogeler.map((oge) => {
          const etkin = oge.etkinYollar.some((desen) => yolEslesir(desen, yol));
          return (
            <li key={oge.id}>
              <Link
                href={oge.yol}
                onClick={gezinince}
                aria-current={oge.yol === yol ? "page" : etkin ? "true" : undefined}
                className="flex min-h-11 items-center gap-3 rounded-md border-l-4 border-transparent px-3 py-2 hover:bg-menu-ustune aria-[current]:border-menu-isaret aria-[current]:bg-menu-etkin aria-[current]:font-semibold"
              >
                {oge.ikon}
                {oge.baslik}
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
