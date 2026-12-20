import { BosSayfa } from "@/components/ortak/bos-sayfa";
import { sayfaMeta } from "@/lib/sayfalar";

export const metadata = sayfaMeta("rehber", "vakalar");

export default function Sayfa() {
  return <BosSayfa rol="rehber" id="vakalar" />;
}
