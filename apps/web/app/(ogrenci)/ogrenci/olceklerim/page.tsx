import { BosSayfa } from "@/components/ortak/bos-sayfa";
import { YardimNotu } from "@/components/ortak/yardim-notu";
import { METIN } from "@/lib/metinler";
import { sayfaMeta } from "@/lib/sayfalar";

export const metadata = sayfaMeta("ogrenci", "olceklerim");

export default function Sayfa() {
  return (
    <BosSayfa rol="ogrenci" id="olceklerim">
      <YardimNotu metin={METIN.ogrenciYardim} />
    </BosSayfa>
  );
}
