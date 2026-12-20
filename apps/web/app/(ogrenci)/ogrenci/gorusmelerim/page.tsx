import { BosSayfa } from "@/components/ortak/bos-sayfa";
import { sayfaMeta } from "@/lib/sayfalar";

export const metadata = sayfaMeta("ogrenci", "gorusmelerim");

export default function Sayfa() {
  return <BosSayfa rol="ogrenci" id="gorusmelerim" />;
}
