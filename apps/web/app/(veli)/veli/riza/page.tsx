import { BosSayfa } from "@/components/ortak/bos-sayfa";
import { sayfaMeta } from "@/lib/sayfalar";

export const metadata = sayfaMeta("veli", "riza");

export default function Sayfa() {
  return <BosSayfa rol="veli" id="riza" />;
}
