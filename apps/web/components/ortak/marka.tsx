import Link from "next/link";

/** Ad ve köprü kemeri işareti. */
export function Marka({ yol }: { yol?: string }) {
  const icerik = (
    <>
      <svg aria-hidden viewBox="0 0 48 24" className="h-6 w-12" fill="none" stroke="currentColor" strokeWidth="2.5">
        <path d="M1 7h46M5 22c0-9 7-15 19-15s19 6 19 15M14 9v5M24 7v5M34 9v5" strokeLinecap="round" />
      </svg>
      <span className="text-xl font-semibold tracking-wide">KÖPRÜ</span>
    </>
  );
  const sinif = "inline-flex min-h-11 items-center gap-3 rounded-md";
  return yol ? (
    <Link href={yol} className={sinif}>
      {icerik}
    </Link>
  ) : (
    <span className={sinif}>{icerik}</span>
  );
}
