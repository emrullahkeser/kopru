import { BosSayfa } from "@/components/ortak/bos-sayfa";
import { sayfaMeta } from "@/lib/sayfalar";

export const metadata = sayfaMeta("rehber", "veli-onay");

export default function Sayfa() {
  return <BosSayfa rol="rehber" id="veli-onay" />;
}
