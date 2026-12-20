import { BosSayfa } from "@/components/ortak/bos-sayfa";
import { sayfaMeta } from "@/lib/sayfalar";

export const metadata = sayfaMeta("rehber", "ogrenci-detay");

export default function Sayfa() {
  return <BosSayfa rol="rehber" id="ogrenci-detay" />;
}
