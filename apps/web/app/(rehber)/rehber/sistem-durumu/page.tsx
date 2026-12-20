import { BosSayfa } from "@/components/ortak/bos-sayfa";
import { sayfaMeta } from "@/lib/sayfalar";

export const metadata = sayfaMeta("rehber", "sistem-durumu");

export default function Sayfa() {
  return <BosSayfa rol="rehber" id="sistem-durumu" />;
}
