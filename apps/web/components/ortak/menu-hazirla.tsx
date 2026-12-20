import "server-only";

import {
  Activity,
  CalendarCheck,
  ChartColumn,
  ClipboardList,
  Hand,
  KeyRound,
  ListChecks,
  Mail,
  MailCheck,
  MessageSquareReply,
  MessagesSquare,
  ShieldCheck,
  Target,
  Upload,
  Users,
  type LucideIcon,
} from "lucide-react";
import type { ReactNode } from "react";

import { MENULER, MENU_DISI_SAYFALAR, type MenuKosulu, type Rol } from "@/lib/menu";

const IKONLAR: Readonly<Record<string, LucideIcon>> = {
  activity: Activity,
  "calendar-check": CalendarCheck,
  "chart-column": ChartColumn,
  "clipboard-list": ClipboardList,
  hand: Hand,
  "key-round": KeyRound,
  "list-checks": ListChecks,
  mail: Mail,
  "mail-check": MailCheck,
  "message-square-reply": MessageSquareReply,
  "messages-square": MessagesSquare,
  "shield-check": ShieldCheck,
  target: Target,
  upload: Upload,
  users: Users,
};

/** Verisi bağlı sayfalar. Diğerleri hazır olana kadar menüde gösterilmez. */
const HAZIR = new Set(["bugun", "ogrenciler", "gorusme-yukle", "veli-onay", "gorusmelerim", "mesajlar"]);

export interface HazirMenuOgesi {
  id: string;
  baslik: string;
  yol: string;
  ikon: ReactNode;
  /** Madde bu yol desenlerinden birindeyken etkin görünür. */
  etkinYollar: string[];
}

/**
 * Menüyü sunucuda, yalnızca tek rol için hazırlar. Böylece öğrenci ve veliye giden
 * kodda rehber menüsünün metni bulunmaz (ADR-040).
 */
export function menuHazirla(rol: Rol, saglanan: readonly MenuKosulu[] = []): HazirMenuOgesi[] {
  return MENULER[rol]
    .filter((oge) => HAZIR.has(oge.id) && (!oge.kosul || saglanan.includes(oge.kosul)))
    .map((oge) => {
      const Ikon = IKONLAR[oge.ikon];
      if (!Ikon) throw new Error(`Menü ikonu tanımlı değil: ${oge.ikon}`);
      return {
        id: oge.id,
        baslik: oge.baslik,
        yol: oge.yol,
        ikon: <Ikon aria-hidden className="size-5 shrink-0" />,
        etkinYollar: [
          oge.yol,
          ...MENU_DISI_SAYFALAR[rol].filter((s) => s.ustMenuId === oge.id).map((s) => s.yol),
        ],
      };
    });
}
