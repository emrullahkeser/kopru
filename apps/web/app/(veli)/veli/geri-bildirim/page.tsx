import { BosSayfa } from "@/components/ortak/bos-sayfa";
import { sayfaMeta } from "@/lib/sayfalar";

export const metadata = sayfaMeta("veli", "geri-bildirim");

export default function Sayfa() {
  return <BosSayfa rol="veli" id="geri-bildirim" />;
}
