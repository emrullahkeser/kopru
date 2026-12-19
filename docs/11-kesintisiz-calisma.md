# 11 — Kesintisiz Çalışma Protokolü

> **Amaç:** Bu klasörü sıfırdan açan bir Claude Code oturumunun işi yarıda bırakmadan sürdürmesi; kesilirse de hiçbir şey kaybetmeden tek bir komutla kaldığı yerden devam etmesi.
> **Sahibi:** orkestratör (ana oturum). Kurallar `CLAUDE.md` 0. ve 2. bölümle birlikte geçerlidir.

## 1. Gerçekçi beklenti
Hiçbir oturumun kesilmeyeceği garanti edilemez: bağlam penceresi dolar (Claude Code eski konuşmayı otomatik özetler), kullanım limiti dolar, makine kapanır. Bu yüzden hedef ikiye ayrılır:
1. **Kesilmeye yol açan sebepleri önceden kaldırmak** (3. ve 4. bölüm).
2. **Kesilince kayıpsız devam etmek:** Bilgi sohbette değil repoda durur (`PROGRESS.md`, `DECISIONS.md`, commit'ler). Yeni oturum yalnızca repoyu okuyarak devam eder.

## 2. Başlangıç komutları (kullanıcı yeni oturumda yazar)
**İlk kez kodlamaya geçerken:**
```text
Kodlamaya başla. CLAUDE.md'deki devir protokolünü uygula: docs/10 B bölümündeki denetimi çalıştır, eksikleri ve riskleri bana raporla, onayımı bekle.
```
**Kaldığı yerden devam ederken (her yeni oturumda):**
```text
CLAUDE.md'deki devir protokolünü uygula. docs/PROGRESS.md'deki "Süren" iş varsa oradan, yoksa "Sıradaki" listesinin başından devam et. Her iş paketinden sonra PROGRESS.md'yi güncelle ve commit at. Push yapma.
```

## 3. Bağlamı korumak (oturumun dolmasını geciktirir)
- Ana oturum (orkestratör) belgelerin hepsini baştan sona okumaz. Okuma sırası: `CLAUDE.md` (otomatik yüklenir) → `PROGRESS.md` → `DECISIONS.md` (başlıklar ve paketle ilgili ADR'ler) → yalnızca o paketin ilgili bölümü (ör. `04` 4.6).
- Kod yazma işi personalara (alt ajanlara) devredilir. Ana oturumun bağlamına yalnızca onların kısa raporu girer.
- Uzun çıktılar (paket kurulumu, test logu, derleme) dosyaya yazılır; yalnızca son satırlar ve hata satırları okunur.
- Uzun süren komutlar (paket kurulumu, model indirme, PISA dosyası okuma) arka planda çalıştırılır.

## 4. İş paketi kuralları
- **Boyut:** Bir paket tek persona, tek sahiplik alanı (`CLAUDE.md` 3. bölüm), en fazla yaklaşık 1-2 saatlik iş; kabul ölçütü bir M-numarasına bağlı ve testi var.
- **Paket başında:** `PROGRESS.md` "Süren" bölümüne paket adı, persona, dokunulacak dosyalar ve ilk komut yazılır; commit atılır.
- **Paket sonunda:** test (`qa-test`) → inceleme (`guvenlik-etik`, gerekiyorsa) → `PROGRESS.md` → commit. Commit atılmadan sonraki pakete geçilmez.
- **Yarıda kalırsa** (bağlam veya limit uyarısı): "Süren" bölümüne dosya, adım, son çalışan komut ve sıradaki komut yazılır; commit atılır. Yeni oturum buradan başlar.
- **Push yok.** Uzak depoya gönderim yalnızca kullanıcı isterse.

## 5. Kesintiye yol açan şeyleri önceden kaldırmak (kullanıcı işi)
| Sebep | Önlem |
|---|---|
| Her yeni komut türünde izin sorulması | Oturumu başlatmadan önce izin modunu ve izin verilen komutları (ör. `npm`, `pip`, `pytest`, `git add`, `git commit`; `git push` hariç) **kullanıcı kendisi** ayarlar. Claude kendi izin ayarlarını değiştirmez. |
| Eksik sır veya hesap (`.env`, Claude API) | `.env` önceden hazırlanır (`.env.example`'daki bütün anahtarlar). Eksikse Claude durur ve sorar; bu bekleme süresi kayıptır. |
| Uzun indirmeler | Node.js, `node_modules`, Python paketleri, PISA 2022 öğrenci dosyası (yaklaşık 2 GB), varsa yerel model oturumdan önce indirilir (`10` A1). |
| Etkileşimli komutlar | Proje oluşturucular etkileşimsiz bayraklarla çalıştırılır (ör. `--yes`); `git rebase -i` gibi etkileşimli komutlar kullanılmaz. |
| Kullanım limiti | Paket sınırında durmak her zaman güvenlidir; büyük paketlere limitin başında başlanır. |

## 6. Hackathondan önce geliştirme
Hackathon kuralları önceden geliştirmeyi kısıtlamıyor (kullanıcı teyidi, 19.12.2026). Fazın PLANLAMA'dan UYGULAMA'ya geçmesi yine kullanıcının "kodlamaya başla" onayıyla olur. Geçişten sonra önerilen sıra:
1. **Gerçek veri analizleri (M24):** PISA 2022 Türkiye analizi ve UCI üzerinde model kalite raporu. Sunumdaki sayılar buradan gelir ve sonucu önceden bilinmez; en erken başlanacak iş budur.
2. **Sentetik üreteç ve model (M2):** `ai/sentetik.py`, `ai/egit.py`.
3. **YZ güvenlik değerlendirme setinin vaka metinleri (M22).**
4. **İskelet:** backend, frontend, kimlik doğrulama, rol layout'ları (M1).
5. **Metinler (urun-ux):** öğretmen önerileri, veli engel seçenekleri, endişe bildirimi formu, güvenli saklama kartı.

Hackathonun 24 saati entegrasyon, demo akışı, cilalama ve provaya kalır; `05` 3. bölümdeki saat planı buna göre daha rahat uygulanır.

## 7. Oturum sonu kontrol listesi
- [ ] Testler yeşil mi (çalıştırılan komut ve sonucu `PROGRESS.md`'de)?
- [ ] "Süren" ve "Sıradaki" güncel mi?
- [ ] Commit atıldı mı (push yok)?
- [ ] Yeni bir karar alındıysa `DECISIONS.md`'ye yazıldı mı?
