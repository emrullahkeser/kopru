import type { ReactNode } from "react";

import { Marka } from "@/components/ortak/marka";

/** Menüsüz sayfalar: giriş ve bulunamadı. */
export function TekMesaj({ baslik, metin, children }: { baslik: string; metin: string; children?: ReactNode }) {
  return (
    <main id="icerik" tabIndex={-1} className="mx-auto flex min-h-dvh max-w-md flex-col justify-center gap-8 px-4 py-10">
      <div className="text-primary">
        <Marka />
      </div>
      <div className="flex flex-col gap-3">
        <h1 className="text-3xl font-semibold text-balance">{baslik}</h1>
        <p className="text-lg text-muted-foreground">{metin}</p>
      </div>
      {children}
    </main>
  );
}
