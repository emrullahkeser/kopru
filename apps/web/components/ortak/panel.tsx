import type { ComponentProps, ReactNode } from "react";

import { cn } from "@/lib/utils";

/** Başlık şeritli, ince kenarlıklı bölüm. */
export function Panel({ baslik, yan, children }: { baslik: string; yan?: ReactNode; children: ReactNode }) {
  return (
    <section className="border bg-card">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b bg-secondary px-4 py-2.5">
        <h2 className="font-semibold text-primary-koyu">{baslik}</h2>
        {yan}
      </div>
      {children}
    </section>
  );
}

export function SayfaBasligi({ baslik, aciklama, yan }: { baslik: string; aciklama?: ReactNode; yan?: ReactNode }) {
  return (
    <header className="flex flex-wrap items-end justify-between gap-4">
      <div className="flex flex-col gap-1">
        <h1 className="text-2xl font-semibold text-balance">{baslik}</h1>
        {aciklama && <p className="max-w-prose text-muted-foreground">{aciklama}</p>}
      </div>
      {yan}
    </header>
  );
}

/** Dar ekranda yatay kayan tablo. */
export function Tablo({ basliklar, children }: { basliklar: string[]; children: ReactNode }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse text-left">
        <thead>
          <tr className="bg-primary text-primary-foreground">
            {basliklar.map((b) => (
              <th key={b} scope="col" className="px-4 py-2 font-semibold whitespace-nowrap">
                {b}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="[&>tr:nth-child(even)]:bg-background [&>tr]:border-t [&_td]:px-4 [&_td]:py-2">{children}</tbody>
      </table>
    </div>
  );
}

export const BosSatir = ({ children }: { children: ReactNode }) => (
  <p className="px-4 py-5 text-muted-foreground">{children}</p>
);

export function Etiket({ ton = "notr", children }: { ton?: "notr" | "vurgu" | "acil"; children: ReactNode }) {
  return (
    <span
      className={cn(
        "inline-block border px-2 py-0.5 text-sm font-semibold whitespace-nowrap",
        ton === "notr" && "border-input text-muted-foreground",
        ton === "vurgu" && "border-primary bg-secondary text-primary-koyu",
        ton === "acil" && "border-destructive text-destructive",
      )}
    >
      {children}
    </span>
  );
}

export function HataKutusu({ metin }: { metin: string | null }) {
  return (
    <div role="alert">
      {metin && <p className="border border-destructive bg-card px-4 py-3 text-destructive">{metin}</p>}
    </div>
  );
}

const ALAN =
  "min-h-11 w-full border border-input bg-card px-3 py-2 placeholder-shown:bg-secondary focus:bg-card disabled:opacity-60";

export const Girdi = ({ className, ...p }: ComponentProps<"input">) => <input className={cn(ALAN, className)} {...p} />;
export const Secim = ({ className, ...p }: ComponentProps<"select">) => <select className={cn(ALAN, className)} {...p} />;
export const CokSatir = ({ className, ...p }: ComponentProps<"textarea">) => (
  <textarea className={cn(ALAN, className)} {...p} />
);

export function Alan({ id, etiket, yardim, children }: { id: string; etiket: string; yardim?: string; children: ReactNode }) {
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="font-semibold">
        {etiket}
      </label>
      {children}
      {yardim && (
        <p id={`${id}-yardim`} className="text-sm text-muted-foreground">
          {yardim}
        </p>
      )}
    </div>
  );
}
