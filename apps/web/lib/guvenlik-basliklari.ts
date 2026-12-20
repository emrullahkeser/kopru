/** Bütün yanıtlara eklenen sabit başlıklar. Sayfaların CSP'si istek başına proxy.ts'te üretilir. */
export const SABIT_BASLIKLAR = [
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "Referrer-Policy", value: "no-referrer" },
  { key: "Cross-Origin-Opener-Policy", value: "same-origin" },
  { key: "Cross-Origin-Resource-Policy", value: "same-origin" },
  {
    key: "Permissions-Policy",
    value: "camera=(), microphone=(self), geolocation=(), display-capture=(), payment=(), usb=()",
  },
];

/** API yanıtı sayfa olarak açılırsa hiçbir şey çalıştıramaz ve ara belleğe yazılmaz. */
export const API_BASLIKLARI = [
  { key: "Content-Security-Policy", value: "default-src 'none'; frame-ancestors 'none'" },
  { key: "Cache-Control", value: "no-store" },
];

export function sayfaCsp(nonce: string, gelistirme: boolean): string {
  return [
    "default-src 'self'",
    // Geliştirme araçları eval ve satır içi stil ister; üretimde ikisi de kapalıdır.
    `script-src 'self' 'nonce-${nonce}' 'strict-dynamic'${gelistirme ? " 'unsafe-eval'" : ""}`,
    `style-src 'self' ${gelistirme ? "'unsafe-inline'" : `'nonce-${nonce}'`}`,
    "img-src 'self' data:",
    "font-src 'self'",
    "connect-src 'self'",
    "media-src 'self'",
    "object-src 'none'",
    "base-uri 'none'",
    "form-action 'self'",
    "frame-ancestors 'none'",
  ].join("; ");
}
