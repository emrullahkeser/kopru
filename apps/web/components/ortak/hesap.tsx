"use client";

import { LogOut } from "lucide-react";
import { usePathname } from "next/navigation";
import { useEffect } from "react";

import { Button } from "@/components/ui/button";
import { gonder } from "@/lib/istek";
import { GIRIS_YOLU } from "@/lib/menu";

/** Ad ve çıkış. Sayfa değiştikçe oturumu tazeler; sayfaları çizen sunucu çerez yazamaz. */
export function Hesap({ ad }: { ad: string }) {
  const yol = usePathname();

  useEffect(() => {
    fetch("/api/auth/ben")
      .then((y) => y.status === 401 && window.location.assign(GIRIS_YOLU))
      .catch(() => undefined);
  }, [yol]);

  async function cik() {
    await gonder("/auth/cikis").catch(() => undefined);
    window.location.assign(GIRIS_YOLU);
  }

  return (
    <div className="flex items-center gap-3">
      <span className="hidden font-semibold sm:inline">{ad}</span>
      <Button variant="outline" onClick={cik}>
        <LogOut aria-hidden />
        Çıkış
      </Button>
    </div>
  );
}
