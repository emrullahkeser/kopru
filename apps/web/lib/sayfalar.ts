import "server-only";

import type { Metadata } from "next";

import { MENULER, MENU_DISI_SAYFALAR, type Rol } from "./menu";

/** Başlık ve açıklamanın tek kaynağı menu.ts'tir; bilinmeyen kimlik derlemeyi durdurur. */
export function sayfaBilgisi(rol: Rol, id: string): { baslik: string; aciklama: string } {
  const sayfa = [...MENULER[rol], ...MENU_DISI_SAYFALAR[rol]].find((s) => s.id === id);
  if (!sayfa) throw new Error(`menu.ts içinde sayfa yok: ${rol}/${id}`);
  return sayfa;
}

export function sayfaMeta(rol: Rol, id: string): Metadata {
  const { baslik, aciklama } = sayfaBilgisi(rol, id);
  return { title: baslik, description: aciklama };
}
