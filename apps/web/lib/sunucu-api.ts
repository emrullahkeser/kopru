import "server-only";

import { cookies } from "next/headers";
import { notFound, redirect } from "next/navigation";
import { cache } from "react";

import { apiAdresi } from "./api-adresi";
import type { Ben } from "./api-tipleri";
import { BASLANGIC_YOLU, GIRIS_YOLU, type Rol } from "./menu";
import { OTURUM_CEREZI } from "./oturum";

/** Sunucu bileşeninden API'ye okuma isteği; kullanıcının oturum çerezini taşır. */
export async function apiOku<T>(yol: string): Promise<T> {
  const cerez = (await cookies()).get(OTURUM_CEREZI)?.value;
  if (!cerez) redirect(GIRIS_YOLU);
  const yanit = await fetch(`${apiAdresi(process.env.API_IC_URL)}${yol}`, {
    headers: { Cookie: `${OTURUM_CEREZI}=${cerez}` },
    cache: "no-store",
  });
  if (yanit.status === 401) redirect(GIRIS_YOLU);
  if (yanit.status === 404 || yanit.status === 422) notFound();
  if (!yanit.ok) throw new Error(`API ${yanit.status}`);
  return yanit.json() as Promise<T>;
}

export const benOku = cache(() => apiOku<Ben>("/auth/ben"));

/** Rol yerleşimleri çağırır: başka rolün kullanıcısı kendi başlangıç sayfasına gider. */
export async function rolIste(rol: Rol): Promise<Ben> {
  const ben = await benOku();
  if (ben.rol !== rol) redirect(BASLANGIC_YOLU[ben.rol]);
  return ben;
}
