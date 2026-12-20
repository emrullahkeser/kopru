import { NextResponse, type NextRequest } from "next/server";

import { sayfaCsp } from "@/lib/guvenlik-basliklari";
import { GIRIS_YOLU } from "@/lib/menu";
import { OTURUM_CEREZI } from "@/lib/oturum";

const ROL_ALANI = /^\/(rehber|ogrenci|veli)(\/|$)/;

/**
 * Next.js 16'da middleware'in yeni adı.
 *
 * Buradaki yönlendirme yalnızca kolaylıktır, yetki denetimi DEĞİLDİR: JWT imzası
 * doğrulanmaz (sır arayüze verilmez), çerezin var olması yeterlidir. Asıl yetkiyi
 * her istekte API denetler; sayfalar API'den gelmeyen hiçbir kişisel veri içermez.
 */
export function proxy(istek: NextRequest) {
  if (ROL_ALANI.test(istek.nextUrl.pathname) && !istek.cookies.get(OTURUM_CEREZI)?.value) {
    return NextResponse.redirect(new URL(GIRIS_YOLU, istek.url));
  }

  const nonce = Buffer.from(crypto.randomUUID()).toString("base64");
  const csp = sayfaCsp(nonce, process.env.NODE_ENV === "development");

  // Next.js nonce'u istekteki CSP başlığından okuyup kendi betiklerine ekler.
  const basliklar = new Headers(istek.headers);
  basliklar.set("x-nonce", nonce);
  basliklar.set("Content-Security-Policy", csp);

  const yanit = NextResponse.next({ request: { headers: basliklar } });
  yanit.headers.set("Content-Security-Policy", csp);
  return yanit;
}

export const config = {
  // /api burada geçmez: ara katman istek gövdesini belleğe alır ve büyük ses dosyasını keser.
  matcher: ["/((?!api/|api$|_next/|icon\\.svg$).*)"],
};
