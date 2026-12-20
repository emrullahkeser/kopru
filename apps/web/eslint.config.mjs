import { defineConfig, globalIgnores } from "eslint/config";
import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";

// ADR-040: öğrenci ve veli tarafı rehber bileşenini yüklemez. Ortak bileşenler de
// yükleyemez; yoksa yasak dolaylı yoldan delinir.
const MESAJ = "Öğrenci, veli ve ortak kod rehber bileşeni yükleyemez (ADR-040).";
const REHBER_YOLU = String.raw`(^|/)(\(rehber\)|rehber)(/|$)`;

export default defineConfig([
  ...nextVitals,
  ...nextTs,
  {
    files: [
      "app/(ogrenci)/**/*.{ts,tsx}",
      "app/(veli)/**/*.{ts,tsx}",
      "app/giris/**/*.{ts,tsx}",
      "app/*.{ts,tsx}",
      "components/{ogrenci,veli,ortak,ui}/**/*.{ts,tsx}",
      "lib/**/*.{ts,tsx}",
    ],
    rules: {
      "no-restricted-imports": ["error", { patterns: [{ regex: REHBER_YOLU, message: MESAJ }] }],
      "no-restricted-syntax": [
        "error",
        {
          selector: `ImportExpression[source.value=/${REHBER_YOLU.replaceAll("/", String.raw`\u002F`)}/]`,
          message: MESAJ,
        },
        {
          selector: "ImportExpression[source.type!='Literal']",
          message: "Dinamik import yolu sabit metin olmalı; yoksa rehber sınırı denetlenemez (ADR-040).",
        },
      ],
    },
  },
  globalIgnores([".next/**", "next-env.d.ts"]),
]);
