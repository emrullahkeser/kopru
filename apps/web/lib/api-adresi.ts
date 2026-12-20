const VARSAYILAN = "http://127.0.0.1:8000";
const LOOPBACK = new Set(["127.0.0.1", "localhost", "[::1]"]);

/**
 * `/api` aktarımının iç hedefi. Görüşme verisi bu adrese gittiği için yalnızca
 * loopback kabul edilir (ADR-011); başka bir değer derlemeyi ve açılışı durdurur.
 */
export function apiAdresi(deger: string | undefined): string {
  const ham = deger?.trim() || VARSAYILAN;
  const url = URL.canParse(ham) ? new URL(ham) : null;
  // Kullanıcı bilgisi, yol ve sorgu da elenir: yalnızca köken (origin) beklenir.
  if (!url || url.protocol !== "http:" || !LOOPBACK.has(url.hostname) || url.href !== `${url.origin}/`) {
    throw new Error("API_IC_URL yalnızca http://127.0.0.1:PORT biçiminde bir loopback adresi olabilir.");
  }
  return url.origin;
}
