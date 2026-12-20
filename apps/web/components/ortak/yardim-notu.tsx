/** Destek hattı metni; numaralar aranabilir bağlantıdır, metin olarak da okunur. */
export function YardimNotu({ metin }: { metin: string }) {
  return (
    <p className="max-w-prose border-l-4 border-primary bg-secondary px-4 py-3">
      {metin.split(/(ALO 183|112)/).map((parca, i) =>
        i % 2 ? (
          <a key={i} href={`tel:${parca.replace(/\D/g, "")}`} className="font-semibold underline underline-offset-4">
            {parca}
          </a>
        ) : (
          parca
        ),
      )}
    </p>
  );
}
