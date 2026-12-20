/** `[id]` parçası tek bir yol bölümüyle eşleşir; alt sayfalar da etkin sayılır. */
export function yolEslesir(desen: string, yol: string): boolean {
  const beklenen = desen.split("/");
  const gelen = yol.split("/");
  return beklenen.every((parca, i) => (parca.startsWith("[") ? Boolean(gelen[i]) : parca === gelen[i]));
}
