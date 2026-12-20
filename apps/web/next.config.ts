import type { NextConfig } from "next";

import { apiAdresi } from "./lib/api-adresi";
import { API_BASLIKLARI, SABIT_BASLIKLAR } from "./lib/guvenlik-basliklari";

// Telemetri depodan kapatılır; makine ayarına bağlı değildir (ADR-045).
process.env.NEXT_TELEMETRY_DISABLED = "1";

const ayar: NextConfig = {
  poweredByHeader: false,
  // Görsel dönüştürme ucu kullanılmıyor; LAN'a açık yüzeyi küçültür.
  images: { unoptimized: true },
  // Sürüm uyarısı için npm kayıt sunucusuna gitmesin ve depoya AGENTS.md yazmasın.
  agentRules: false,
  experimental: { agentUpgrade: false },
  async headers() {
    return [
      { source: "/:path*", headers: SABIT_BASLIKLAR },
      { source: "/api/:path*", headers: API_BASLIKLARI },
    ];
  },
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${apiAdresi(process.env.API_IC_URL)}/:path*` }];
  },
};

export default ayar;
