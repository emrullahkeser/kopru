# Kalibrasyon Soruları ve Yönergesi

> Kaynak: `docs/04` 3.1, ADR-042. Sahibi: urun-ux. Gerçek alanda psikolojik danışman incelemesi gerekir.

**Amaç:** Öğrencinin olağan konuşmasını tanımak. Hedef, toplam 30-60 saniye **öğrenci** konuşmasıdır; `KALIBRASYON_MIN_SANIYE` altında durum "yetersiz" olur ve ses tonu karşılaştırması yapılmaz.

**Ne zaman:** Ses kaydı ve ses tonu analizi rızası varsa, ilk görüşmenin başında. Ses tonu rızası yoksa bu sorular gerekmez.

## Rehberin ekranda göreceği yönerge
| Anahtar | Metin |
|---|---|
| `kalibrasyon.baslik` | Kısa ısınma soruları |
| `kalibrasyon.yonerge1` | Aşağıdaki soruları sohbet eder gibi sorun. Öğrencinin toplam 30-60 saniye konuşması yeterli. |
| `kalibrasyon.yonerge2` | Araya girmeyin, yanıtları yorumlamayın. Doğru ya da yanlış yanıt yok. |
| `kalibrasyon.yonerge3` | Öğrenci bir soruyu geçmek isterse sonrakine geçin. |
| `kalibrasyon.yonerge4` | Konu duygusal bir yere giderse soruları bırakın ve öğrenciyi dinleyin. Bu kaydı kalibrasyon olarak işaretlemeyin. |
| `kalibrasyon.yonerge5` | Öğrenci hasta, çok yorgun veya gerginse kalibrasyonu başka güne bırakın. |

**Öğrenciye söylenecek (ortaokul):** "Önce birkaç kolay soru soracağım. Bilgisayar, sesinin her zamanki hâlini bu bölümden öğrenecek. İstemediğin soruyu geçebiliriz."

**Öğrenciye söylenecek (lise, üniversite):** "Başlamadan birkaç gündelik soru soracağım. İzin verdiğin ses tonu analizi, sonraki konuşmalarını bu bölümle karşılaştırıyor. İstemediğin soruyu geçebiliriz."

## Sorular
| | Ortaokul | Lise | Üniversite |
|---|---|---|---|
| 1 | Şu anda bu odada neler görüyorsun, anlatır mısın? | Bu odayı hiç görmemiş birine nasıl anlatırdın? | Bu odayı hiç görmemiş birine nasıl tarif ederdin? |
| 2 | Kâğıttan uçak ya da başka bir şey nasıl yapılır, adım adım anlatır mısın? | Bildiğin basit bir işi adım adım nasıl yaparsın? | Çay veya kahve nasıl hazırlanır, adım adım anlatır mısın? |
| 3 | Hangi mevsimi seversin? O mevsimde hava nasıl olur? | Dört mevsimi hava durumuna göre karşılaştırır mısın? | Bu şehirde hava yıl boyunca nasıl değişir? |
| 4 | Bildiğin bir oyunun kurallarını anlatır mısın? | Bildiğin bir oyunun veya sporun kurallarını anlatır mısın? | Kapıdan kütüphaneye nasıl gidilir, tarif eder misin? |

## Süre yetmezse ek sorular (bütün yaşlar)
1. Sevdiğin bir hayvanı, hiç görmemiş birine nasıl anlatırdın?
2. Bir bitkiye nasıl bakılır, neler yapmak gerekir?
3. Trafik ışıklarında karşıya nasıl geçilir, adım adım anlatır mısın?

Yanıt kısa kalırsa yalnızca şunu ekleyin: "Biraz daha anlatır mısın?" Yine yetmezse zorlamayın: `guven.kalibrasyon.yetersiz.aciklama` metni görünür ve sonraki görüşmede yeniden denenir.

## Neden bu sorular?
- Öğrenciyi 10-20 saniye konuşturan **tarif ve betimleme** soruları seçildi; tek sözcükle yanıtlanan sorular süreyi doldurmaz.
- Aile, arkadaş, not, para, tatil, ev, yemek ve "dün ne yaptın" gibi sorular bilerek yok: kimi öğrencide yük taşır ve olağan konuşmayı bozar. `docs/04` 3.1'deki "Dün okuldan sonra ne yaptın?" ve "En sevdiğin yemek ne?" yalnızca örnektir; yerlerine bu liste önerilir.
- Her görüşmeye aynı türden bir soruyla başlamak, nötr açılış bölümünün referansı güncellemesine yardım eder.
