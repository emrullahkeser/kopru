"use client";

import { setNonce } from "get-nonce";

/**
 * Radix pencereleri kaydırma kilidi için çalışma anında <style> ekler; CSP'nin
 * bunu kabul etmesi için isteğin nonce değeri kütüphaneye verilir.
 */
export function NonceAyarla({ nonce }: { nonce: string }) {
  if (typeof window !== "undefined") setNonce(nonce);
  return null;
}
