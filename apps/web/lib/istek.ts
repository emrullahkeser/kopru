import { GIRIS_YOLU } from "./menu";
import { METIN } from "./metinler";

/** Tarayıcıdan API'ye yazma isteği. Hata iletisi API'nin Türkçe iletisidir. */
export async function gonder<T = void>(yol: string, govde?: object | FormData): Promise<T> {
  let yanit: Response;
  try {
    yanit = await fetch(`/api${yol}`, {
      method: "POST",
      ...(govde instanceof FormData
        ? { body: govde }
        : govde && { body: JSON.stringify(govde), headers: { "Content-Type": "application/json" } }),
    });
  } catch {
    throw new Error("Sunucuya ulaşılamadı. Bağlantıyı denetleyip yeniden deneyin.");
  }
  if (yanit.ok) return (yanit.status === 204 ? undefined : await yanit.json()) as T;
  const hata = (await yanit.json().catch(() => null)) as { kod?: string; ileti?: string } | null;
  if (hata?.kod === "oturum_gerekli") window.location.assign(GIRIS_YOLU);
  throw new Error(hata?.ileti ?? METIN.hataGenel);
}
