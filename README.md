# KÖPRÜ

Rehber öğretmenin, öğrenciyle rızayla kaydettiği görüşmeyi bu bilgisayarda analiz edip karar destek kartına çeviren demo.

## Çalıştırma

Depo klasöründe PowerShell açın:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\baslat.ps1
```

`KÖPRÜ hazır` yazınca http://localhost:3000 adresini açın. Kapatmak için Ctrl+C. Demo verisi her açılışta sıfırlanır.

Sesi gerçek modellerle işlemek için (NVIDIA GPU ve `data\modeller` gerekir):

```powershell
powershell -ExecutionPolicy Bypass -File scripts\baslat.ps1 -Gercek
```

| Rol | Kullanıcı adı | Parola |
|---|---|---|
| Rehber | `rehber1`, `rehber2` | `kopru-rehber-demo` |
| Veli | `veli1` (Defne), `veli2` (Mert) | `kopru-veli-demo` |
| Öğrenci | `ogrenci1` (Defne), `ogrenci2` (Mert) | `kopru-ogrenci-demo` |

## Kullanılan modeller

Hepsi bu bilgisayarda çalışır; görüşme sesi ve metni dışarı gönderilmez. **Model dosyaları bu depoda yoktur**, `data\modeller` klasörüne ayrıca indirilir. Demo kipinde model çalışmaz, hazır sentetik sonuçlar kullanılır.

| Görev | Model | `data\modeller` altındaki klasör |
|---|---|---|
| Konuşulan bölümleri bulma | Silero VAD (`silero-vad` 6.3) | yok, Python paketiyle gelir |
| Konuşmacı ayırma (diarization) | WeSpeaker ResNet34 (`pyannote/wespeaker-voxceleb-resnet34-LM`) | `konusmaci_wespeaker` |
| Konuşma tanıma | Whisper `large-v3` (`faster-whisper`) | `stt_large_v3` |
| Sesten duygu analizi | emotion2vec+ large (`emotion2vec/emotion2vec_plus_large`) | `duygu_large` |
| Türkçe metinde konu analizi | Bilge-embedding-1B (`BILGEM-AI/Bilge-embedding-1B`) | `bilge_embedding_1b` |
| Ad ve yer gizleme | Türkçe BERT NER (`saribasmetehan/bert-base-turkish-uncased-ner`) | `ner_saribas_uncased` |

Metindeki endişe ifadeleri ve acil durumlar model ile değil, ifade kurallarıyla bulunur. Modeller şimdilik yalnızca sentetik seslerle denendi; gerçek çocuk konuşmasındaki doğruluk bilinmiyor.

## Ses dosyaları (`data\demo-sesler`)

- `demo_*.wav`: demo kipi içindir. Sesin kendisi boştur, içindeki imza hazır senaryoyu seçer.
- `gercek_*.wav`: `-Gercek` kipi içindir. Yeni kayıt: `.venv\Scripts\python.exe eval_lab\senaryolar\seslendir.py kotulesen-1 3`

Ses tonu uyarısını gerçek modellerle görmek için aynı öğrenciye sırayla `gercek_kotulesen-1_1`, `_2` ve `_3` dosyalarını yükleyin; ilk ikisi öğrencinin olağan konuşmasını öğretir (en az 30 saniye). Üçüncü kayıtta öğrencinin sesi yapay olarak yavaşlatılıp kısıldı (`--yavas-kisik`). Uyarı **Bugün** ekranına düşer.

## Yeni bilgisayarda kurulum

Python 3.13 ve Node.js kurulu olmalı:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\kurulum.ps1 -EnvAtla
```

Gerçek modeller için sonuna `-YapayZeka` ekleyin ve `data\modeller` klasörünü kopyalayın.

Mimari: `docs/04-muhendislik-mimarisi.md`. Kararlar: `docs/DECISIONS.md`. Güncel durum: `docs/PROGRESS.md`.
