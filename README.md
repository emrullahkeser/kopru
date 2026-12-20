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

## Model mimarisi (hedef sürüm)

| Görev | Model |
|---|---|
| Konuşulan bölümleri bulma | Silero VAD |
| Konuşmacı ayırma (diarization) | WeSpeaker ResNet34 (`pyannote/wespeaker-voxceleb-resnet34-LM`) |
| Konuşma tanıma | WhisperX (Whisper `large-v3`) |
| Gelişmiş Türkçe metin duygu analizi | RoBERTa |
| Sesten duygu analizi | emotion2vec+ large (`emotion2vec/emotion2vec_plus_large`) |
| Türkçe metinde konu analizi | Bilge-embedding-1B (`BILGEM-AI/Bilge-embedding-1B`) |
| Ad ve yer gizleme | Türkçe BERT NER (`saribasmetehan/bert-base-turkish-uncased-ner`) |

Modeller yerelde çalışır; görüşme sesi ve metni dışarı gönderilmez. Duygu analizi öğrenciyi kendi olağan konuşmasıyla karşılaştırır, belirgin değişimi rehber öğretmene uyarı olarak gösterir ve tanı koymaz. Acil durumlar ayrıca ifade kurallarıyla denetlenir.

**Model dosyaları bu depoda yoktur.** `-Gercek` kipinin `data\modeller` altında aradığı klasörler: `konusmaci_wespeaker`, `stt_large_v3`, `duygu_large`, `bilge_embedding_1b`, `ner_saribas_uncased`. Modeller şimdilik yalnızca sentetik seslerle denendi.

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
