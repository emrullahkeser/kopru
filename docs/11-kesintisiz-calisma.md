# 11 — Yeni Oturumu Başlatma ve Kesintisiz Çalışma

> **Amaç:** Bu klasörü sıfırdan (başka bir hesapta veya makinede) açan bir Claude Code oturumunun işi yarıda bırakmadan sürdürmesi; kesilirse hiçbir şey kaybetmeden tek bir komutla kaldığı yerden devam etmesi.
> **Sahibi:** orkestratör. Kurallar `CLAUDE.md` 0. ve 2. bölümle birlikte geçerlidir.

## 1. Gerçekçi beklenti
Hiçbir oturumun kesilmeyeceği garanti edilemez: bağlam dolar, kullanım limiti dolar, makine kapanır. Hedef: (1) kesilme sebeplerini önceden kaldırmak (5. bölüm); (2) kesilince kayıpsız devam etmek. Bilgi sohbette değil repoda durur (`PROGRESS.md`, `DECISIONS.md`, commit'ler).

## 2. Yeni hesapta ilk kez açarken (adım adım)
1. **Klasörü olduğu gibi taşı.** Gizli `.git` ve `.claude` klasörleri dahil (persona tanımları `.claude/agents/` içinde; git geçmişi `.git` içinde). `.env` dosyası varsa ayrıca ve güvenli yoldan taşınır; repoda yoktur.
2. **Hazırlıkları kontrol et:** `docs/10` A bölümü. En az: Node.js LTS (engelleyici), PowerShell betik izni (A1.7), Claude Code izin ayarları (A1.8).
3. **Claude uygulamasında Code sekmesini aç**, klasörü (`asd`) seç.
4. **Model ve efor:** Model **Claude Opus 5.5**. Efor: ilk oturumda (geçiş denetimi, P0 ve mimari ağırlıklı paketler: kasa/şifreleme, işlem hattı, doğrulama laboratuvarı) **xhigh**; günlük paketlerde **high**. **max** kullanılmaz (limiti çok hızlı tüketir). Opus 5.5'in varsayılan eforu medium olduğu için seçiciden açıkça ayarlanır.
5. **İzin modu:** Kullanıcı kendisi seçer (Claude kendi izin ayarlarını değiştirmez). Önerilen izinli komutlar: `python`, `pip`, `pytest`, `npm`, `npx`, `node`, `git add`, `git commit`, `git status`, `git diff`, `git log`; `git push` izinli değil.
6. **İlk mesaj olarak aşağıdaki "ilk kez" komutunu yapıştır.** Claude `docs/10` B denetimini çalıştırır, rapor verir ve onayını bekler. Onaylayınca P0 başlar.

## 3. Başlangıç komutları
**Kısa yol:** Yalnızca `başla` (veya `devam`) yazmak yeterlidir. `CLAUDE.md` 0. bölüm bunu faza göre yorumlar: PLANLAMA fazında geçiş denetimi (rapor + onay bekleme), UYGULAMA fazında kaldığı yerden devam. Aşağıdaki uzun komutlar aynı işi daha açık söyler; bir şey ters giderse onları kullanın.

**İlk kez kodlamaya geçerken:**
```text
Kodlamaya başla. CLAUDE.md'deki devir protokolünü uygula: docs/10 B bölümündeki denetimi çalıştır, eksikleri ve riskleri bana raporla, onayımı bekle. docs/arsiv/ klasörünü kaynak alma.
```
**Kaldığı yerden devam ederken (her yeni oturumda):**
```text
CLAUDE.md'deki devir protokolünü uygula. docs/PROGRESS.md'deki "Süren" iş varsa oradan, yoksa "Sıradaki" listesinin başından devam et. Her iş paketinden sonra PROGRESS.md'yi güncelle ve commit at. Push yapma.
```

## 4. Bağlamı korumak
- Orkestratör belgelerin hepsini baştan sona okumaz: `CLAUDE.md` (otomatik) → `PROGRESS.md` → `DECISIONS.md` (kapsam tablosu ve paketle ilgili ADR'ler) → yalnızca o paketin `04` bölümü.
- Kod yazma işi personalara devredilir; ana oturuma yalnızca kısa rapor girer.
- Uzun çıktılar (kurulum, test logu, model indirme) dosyaya yazılır; yalnızca son ve hata satırları okunur.
- Uzun komutlar (PyTorch kurulumu, model indirme, veri seti açma, eval koşusu) arka planda çalıştırılır.

## 5. İş paketi kuralları
- **Boyut:** Tek persona, tek sahiplik alanı (`CLAUDE.md` 3), en fazla yaklaşık 1-2 saat; kabul ölçütü bir M-numarasına bağlı ve testi var.
- **Başta:** "Süren" bölümüne paket, persona, dokunulacak dosyalar ve ilk komut yazılır; commit.
- **Sonda:** test (`qa-test`, mock modda da) → inceleme (`guvenlik-etik`) → `PROGRESS.md` → commit.
- **Yarıda kalırsa:** "Süren"e dosya, adım, son ve sıradaki komut yazılır; commit.
- **Push yok.**

## 6. Kesintiye yol açan şeyleri önceden kaldırmak (kullanıcı işi)
| Sebep | Önlem |
|---|---|
| Her yeni komut türünde izin sorulması | İzin modu ve izinli komutlar önceden (2. bölüm 5. adım) |
| Eksik sır veya hesap | `.env` önceden (`.env.example`); HF anahtarı ve erişim onayları (`10` A2.1) |
| Uzun indirmeler | Node.js, PyTorch (CUDA 12.8), modeller, veri setleri oturumdan önce veya arka planda |
| Etkileşimli komutlar | Proje oluşturucular etkileşimsiz bayraklarla (ör. `--yes`); `git rebase -i` yok |
| Kullanım limiti | Paket sınırında durmak güvenli; büyük paketlere limitin başında başlanır |

## 7. Geliştirme sırası (hackathondan önce; önceden geliştirme serbest)
Paket listesi ve sırası `PROGRESS.md` "Sıradaki" bölümündedir (P0-P10). Önce **P0: ortam ve GPU duman testi**, çünkü bütün yapay zekâ bileşenleri buna bağlı ve sonucu önceden bilinmiyor. Hackathonun 24 saati entegrasyon, demo, cilalama ve provaya kalır (`05` 3).

## 8. Oturum sonu kontrol listesi
- [ ] Testler yeşil mi (komut ve sonuç `PROGRESS.md`'de)?
- [ ] "Süren" ve "Sıradaki" güncel mi?
- [ ] Commit atıldı mı (push yok)?
- [ ] Yeni karar `DECISIONS.md`'ye yazıldı mı?
