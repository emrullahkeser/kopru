import { redirect } from "next/navigation";

import { GIRIS_YOLU } from "@/lib/menu";

export default function AnaSayfa() {
  redirect(GIRIS_YOLU);
}
