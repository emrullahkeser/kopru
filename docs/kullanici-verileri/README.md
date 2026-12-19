# Kullanıcı Veri Girişi Alanı

> **Amaç:** Otomatik erişime kapalı sayfalardan (ör. OECD), kitaplardan veya kurumlardan senin elle aldığın bilgileri buraya bırakman. Claude bu dosyaları okur, kaynakla karşılaştırır ve `docs/kaynakca.md` içindeki ilgili kaydın durumunu günceller.
> **Sahibi:** Kullanıcı yazar; doğrulamayı orkestratör veya `analist` yapar. Bu klasöre kişisel veri, öğrenci verisi veya parola **koyma**.

## Nasıl kullanılır
1. İlgili şablon dosyasını aç (ör. [oecd-pisa-2022-turkiye.md](oecd-pisa-2022-turkiye.md)). Yeni bir konu için aşağıdaki şablonu kopyalayıp yeni bir dosya aç.
2. Her sayı için: sayfanın adresi, erişim tarihi, sayının kendisi ve sayfada geçtiği cümle (kopyala-yapıştır). Ekran görüntüsü varsa aynı klasöre koy ve adını yaz.
3. Claude'a "kullanıcı verilerini işle" de. Claude:
   - Sayıyı belgelerdeki kullanımla karşılaştırır.
   - Uyuşuyorsa kaynakçadaki durumu "Doğrulandı (kullanıcı tarafından sayfadan aktarıldı, tarih)" yapar.
   - Uyuşmuyorsa belgelerdeki sayıyı düzeltir ve sana farkı bildirir.
   - Dosyanın altına "İşlendi: tarih, etkilenen belgeler" notu ekler.

## Boş şablon
```markdown
## <Konu>
- Sayfa adresi:
- Erişim tarihi:
- Kaynak (kurum, belge adı, tablo/şekil numarası):

| Gösterge | Türkiye | Karşılaştırma (ör. OECD ortalaması) | Sayfadaki cümle veya tablo satırı |
|---|---|---|---|
|  |  |  |  |

Notlar:
```

## Bekleyen doğrulamalar
| Dosya | Ne bekleniyor | Kaynakçada | Durum |
|---|---|---|---|
| [olcekler.md](olcekler.md) | ÇEDDÖ'nün açık adı ve kaynağı; ortaokul ölçeği | ADR-041 | Bekliyor |
| [veri-lisanslari.md](veri-lisanslari.md) | Veri seti ve model lisansları | K91, K92, K96 | Bekliyor |
| [oecd-pisa-2022-turkiye.md](oecd-pisa-2022-turkiye.md) | PISA 2022 Türkiye oranları (eski kapsam; isteğe bağlı, sunum kanıtı) | K71 | İsteğe bağlı |
