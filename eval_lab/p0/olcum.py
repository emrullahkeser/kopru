"""KÖPRÜ P0b: model indirme ve GPU duman testi.

Kullanım (depo kökünden):
  .venv\\Scripts\\python.exe eval_lab/p0/olcum.py indir            # TEK ağ kullanan komut
  .venv\\Scripts\\python.exe eval_lab/p0/olcum.py tumu             # ses + bütün ölçümler + ağ denetimi -> sonuc.json

Ölçümler modelleri yalnızca data/modeller altından, çevrimdışı yükler. Gerçek kişi veya çocuk sesi
kullanılmaz: test sesi Windows'un yerel Türkçe TTS sesiyle uydurma metinden üretilir ve geçici klasörde kalır.
Buradaki doğruluk sayıları temiz sentetik ses / elle yazılmış uydurma cümle üzerindedir; gerçek (çocuk)
konuşmasındaki doğruluk hakkında bir şey söylemez (ADR-044).
"""
from __future__ import annotations

import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
MODEL_DIZINI = Path(os.environ.get("MODEL_DIZINI") or KOK / "data" / "modeller").resolve()
GECICI = Path(os.environ.get("P0_GECICI") or Path(tempfile.gettempdir()) / "kopru_p0").resolve()
SONUC = Path(__file__).with_name("sonuc.json")
INDIRME_SINIRI_GB = 25

_CT2 = ["config.json", "model.bin", "preprocessor_config.json", "tokenizer.json", "vocabulary.json", "README.md"]
_E2V = ["config.yaml", "configuration.json", "model.pt", "tokens.txt", "README.md"]
_BERT = ["config.json", "model.safetensors", "tokenizer.json", "tokenizer_config.json",
         "special_tokens_map.json", "vocab.txt", "README.md"]
_ST = ["config.json", "modules.json", "1_Pooling/config.json", "sentence_bert_config.json",
       "config_sentence_transformers.json", "tokenizer.json", "tokenizer_config.json",
       "special_tokens_map.json", "sentencepiece.bpe.model", "README.md"]

# Bütün modeller ve revizyonlar yalnızca burada. Lisans: model kartının ön bilgisindeki değer (bkz. sonuc.json).
MODELLER: dict[str, dict] = {
    "stt_large_v3": dict(tur="stt", depo="Systran/faster-whisper-large-v3",
                         revizyon="edaa852ec7e145841d8ffdb056a99866b5f0a478", lisans="mit", dosyalar=_CT2),
    "stt_turbo": dict(tur="stt", depo="mobiuslabsgmbh/faster-whisper-large-v3-turbo",
                      revizyon="0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf", lisans="mit", dosyalar=_CT2),
    "duygu_large": dict(tur="duygu", depo="emotion2vec/emotion2vec_plus_large",
                        revizyon="6c303ba987b86b93193de93e34bb2b077a6bedc4", lisans="other", dosyalar=_E2V),
    "duygu_base": dict(tur="duygu", depo="emotion2vec/emotion2vec_plus_base",
                       revizyon="b318240bfe67db81a8c572ecb37ce9c3759b81c9", lisans="other", dosyalar=_E2V),
    "konusmaci_wespeaker": dict(tur="konusmaci", depo="pyannote/wespeaker-voxceleb-resnet34-LM",
                                revizyon="837717ddb9ff5507820346191109dc79c958d614", lisans="cc-by-4.0",
                                dosyalar=["pytorch_model.bin", "config.yaml", "README.md"]),
    "ner_akdeniz_bert": dict(tur="ner", depo="akdeniz27/bert-base-turkish-cased-ner",
                             revizyon="99995f7d2be4b3a28c74f0d36ee97f8c04ee0571", lisans="mit", dosyalar=_BERT),
    "ner_akdeniz_xlmr": dict(tur="ner", depo="akdeniz27/xlm-roberta-base-turkish-ner",
                             revizyon="d720eb0bc37c1c877a8554c4eab4cc2fe56d60a8", lisans="mit",
                             dosyalar=_BERT + ["sentencepiece.bpe.model"]),
    "ner_saribas_uncased": dict(tur="ner", depo="saribasmetehan/bert-base-turkish-uncased-ner",
                                revizyon="1205fa402ed58a34907a6d481543a0e6a57d7d04", lisans="mit",
                                dosyalar=_BERT, kucuk=True),
    "ner_yeniguno_cased": dict(tur="ner", depo="yeniguno/bert-ner-turkish-cased",
                               revizyon="fd25542fee9bde83b991a4997c8ca22d2706c4a7", lisans="mit", dosyalar=_BERT),
    "ner_isakulaksiz_pii": dict(tur="ner", depo="isakulaksiz/turkish-pii-detection",
                                revizyon="70d4894a35fafebca351414f72cc6821dc8e7618", lisans="mit",
                                dosyalar=_BERT, kucuk=True),
    "ner_btniq_kvkk": dict(tur="ner", depo="btniq/kvkk-ner-bert-turkish",
                           revizyon="b39d1ab59661caacedeb96c548bc54adf752b4a6", lisans="mit", dosyalar=_BERT),
    "ner_openmed_279m": dict(tur="ner", depo="OpenMed/OpenMed-PII-Turkish-mSuperClinical-Large-279M-v1",
                             revizyon="6abc655ae45905578b55f96daeb993a113480b12", lisans="apache-2.0",
                             dosyalar=_BERT),
    "gomme_minilm": dict(tur="gomme", depo="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
                         revizyon="e8f8c211226b894fcb81acc59f3b34ba3efd5f42", lisans="apache-2.0",
                         dosyalar=_ST + ["model.safetensors"], onek=""),
    "gomme_e5_base": dict(tur="gomme", depo="intfloat/multilingual-e5-base",
                          revizyon="d128750597153bb5987e10b1c3493a34e5a4502a", lisans="mit",
                          dosyalar=_ST + ["model.safetensors"], onek="query: "),
    "gomme_bge_m3": dict(tur="gomme", depo="BAAI/bge-m3",
                         revizyon="5617a9f61b028005a4858fdac845db406aefb181", lisans="mit",
                         dosyalar=_ST + ["pytorch_model.bin"], onek=""),
}

# İlk tur dışında kalanlar: "indir" varsayılanında yoktur, adıyla istenirse iner. İnmemişse "ölçülmedi" yazılır.
ERTELENEN = {
    "stt_turbo": "large-v3 5 dk kayıtta 2 dakika hedefini tutturamazsa veya VRAM'e sığmazsa",
    "duygu_base": "duygu_large VRAM'e sığmazsa",
    **{ad: "ilk iki NER adayı küçük harfli dökümde yetersiz kalırsa" for ad in (
        "ner_akdeniz_xlmr", "ner_yeniguno_cased", "ner_isakulaksiz_pii", "ner_btniq_kvkk", "ner_openmed_279m")},
    **{ad: "MiniLM 8 konuyu ayırt edemezse" for ad in ("gomme_e5_base", "gomme_bge_m3")},
}
ILK_TUR = [ad for ad in MODELLER if ad not in ERTELENEN]


def yol(ad: str) -> Path:
    return MODEL_DIZINI / ad


def _parca_indir(url: str, hedef: Path, boyut: int) -> None:
    """Kesintiye dayanıklı HTTPS indirme: <dosya>.part üzerinden Range ile kaldığı yerden sürer."""
    import time
    import requests

    parca = hedef.with_name(hedef.name + ".part")
    hedef.parent.mkdir(parents=True, exist_ok=True)
    bos = 0  # art arda ilerlemesiz deneme
    while True:
        var = parca.stat().st_size if parca.exists() else 0
        if var == boyut:
            break
        if var > boyut:
            parca.unlink()
            continue
        try:
            with requests.get(url, headers={"Range": f"bytes={var}-", "User-Agent": "python-requests"},
                              stream=True, timeout=(15, 30)) as r:
                r.raise_for_status()
                if var and r.status_code != 206:
                    raise OSError("sunucu Range desteklemedi")
                with open(parca, "ab") as g:
                    for b in r.iter_content(1 << 18):
                        g.write(b)
        except (requests.RequestException, OSError) as e:
            ilerledi = parca.exists() and parca.stat().st_size > var
            bos = 0 if ilerledi else bos + 1
            if bos >= 40:
                raise RuntimeError(f"{hedef.name}: {type(e).__name__}: {e}") from e
            time.sleep(min(2 * bos, 20))
    parca.replace(hedef)


def _ozet_dogru(p: Path, boyut: int, sha256: str | None, blob: str) -> tuple[bool, str]:
    """LFS dosyasında SHA-256, küçük dosyada git blob özeti sabit revizyondakiyle karşılaştırılır."""
    oz, git = hashlib.sha256(), hashlib.sha1(f"blob {p.stat().st_size}\0".encode())
    with open(p, "rb") as g:
        while b := g.read(1 << 22):
            oz.update(b)
            if not sha256:
                git.update(b)
    dogru = p.stat().st_size == boyut and (oz.hexdigest() == sha256 if sha256 else git.hexdigest() == blob)
    return dogru, oz.hexdigest()


def indir(adlar: list[str]) -> None:
    """Ağ kullanan tek komut: anonim, sabit revizyon, yalnızca listelenen dosyalar, özet doğrulaması."""
    import time
    from concurrent.futures import ThreadPoolExecutor

    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    from huggingface_hub import HfApi, hf_hub_url

    api, plan, toplam = HfApi(token=False), {}, 0
    for ad in adlar:
        m = MODELLER[ad]
        for deneme in range(10):
            try:
                bilgi = api.model_info(m["depo"], revision=m["revizyon"], files_metadata=True, token=False)
                break
            except Exception as e:  # kopan bağlantı
                if deneme == 9:
                    raise
                print(f"{ad}: {type(e).__name__}, yeniden deneniyor", flush=True)
                time.sleep(3)
        if bilgi.gated:
            raise SystemExit(f"{m['depo']}: erişim bekliyor (gated), indirilmez")
        hepsi = {s.rfilename: s for s in bilgi.siblings}
        plan[ad] = (m, bilgi, hepsi, [f for f in m["dosyalar"] if f in hepsi])
        toplam += sum(hepsi[f].size or 0 for f in plan[ad][3])
    print(f"Planlanan indirme: {toplam / 1e9:.2f} GB", flush=True)
    if toplam > INDIRME_SINIRI_GB * 1e9:
        raise SystemExit(f"{INDIRME_SINIRI_GB} GB sınırı aşılıyor, durdu")

    def dosya(ad, f):
        m, _, hepsi, _ = plan[ad]
        s, p = hepsi[f], yol(ad) / f
        uzak = s.lfs.sha256 if s.lfs else None
        for _ in range(2):
            if not p.exists():
                _parca_indir(hf_hub_url(m["depo"], f, revision=m["revizyon"]), p, s.size)
            dogru, oz = _ozet_dogru(p, s.size, uzak, s.blob_id)
            if dogru:
                return f, dict(bayt=s.size, sha256=oz)
            p.unlink()
        raise RuntimeError(f"{ad}/{f}: özet uyuşmuyor")

    def model(ad):
        m, bilgi, hepsi, secilen = plan[ad]
        dosyalar = dict(dosya(ad, f) for f in secilen)
        kayit = dict(depo=m["depo"], revizyon=bilgi.sha,
                     kart_lisansi=(bilgi.card_data or {}).get("license") if bilgi.card_data else None,
                     depoda_kod_dosyasi=[f for f in hepsi if f.endswith(".py") or "requirements" in f],
                     disk_mb=round(sum(d["bayt"] for d in dosyalar.values()) / 1e6, 1), dosyalar=dosyalar)
        (yol(ad) / "manifest.json").write_text(json.dumps(kayit, ensure_ascii=False, indent=1), "utf-8")
        print(f"tamam: {ad} {kayit['disk_mb']} MB", flush=True)

    with ThreadPoolExecutor(3) as h:
        list(h.map(model, adlar))


# ---------------------------------------------------------------------------
# Ölçüm seçimi ve uydurma test içeriği
# ---------------------------------------------------------------------------
SECIM = dict(stt="stt_large_v3", duygu="duygu_large", konusmaci="konusmaci_wespeaker",
             ner="ner_akdeniz_bert", gomme="gomme_minilm")
KORUMA = {"HF_HUB_OFFLINE": "1", "HF_HUB_DISABLE_TELEMETRY": "1", "PYANNOTE_METRICS_ENABLED": "false"}
TEKRAR = 3
SAPMA_SINIRI = 0.15  # (en büyük - en küçük) / ortanca
ORNEKLEME = 16000

# Uydurma görüşme; hiçbir ad, okul veya olay gerçek değildir. Rakam yok (WER normalleştirmesi yalın kalsın).
GORUSME = [
    "Hoş geldin, bugün seninle biraz sohbet etmek istiyorum. Dün okuldan sonra neler yaptın?",
    "Dün eve gittim, biraz dinlendim, sonra kardeşimle parkta top oynadık. Akşam da annem mercimek çorbası yapmıştı.",
    "En sevdiğin yemek hangisi, evde en çok neyi pişiriyorsunuz?",
    "Ben en çok mantıyı severim ama yapması uzun sürdüğü için ancak hafta sonları yiyebiliyoruz.",
    "Peki bu dönem derslerin nasıl gidiyor, zorlandığın bir ders var mı?",
    "Matematik biraz zor geliyor. Konuları sınıfta anlıyorum ama eve gidince soruları tek başıma çözemiyorum.",
    "Bunu öğretmeninle konuşma fırsatın oldu mu, sana nasıl yardımcı olabileceğini sordun mu?",
    "Bir kere sordum, bana ek çalışma kâğıdı verdi. Fakat onları bitirmeye vaktim kalmadı.",
    "Okuldan sonra vaktini en çok ne alıyor, günün nasıl geçiyor anlatır mısın?",
    "Babamın dükkânına yardıma gidiyorum, rafları düzenliyorum. Eve dönünce de çok yorgun oluyorum.",
    "Anladım, hem çalışmak hem ders yetiştirmek kolay değil. Bu durumu evde konuşabiliyor musunuz?",
    "Annem farkında aslında, bana dinlenmemi söylüyor. Ama dükkânda yardım edecek başka kimse yok.",
    "Arkadaşlarınla aran nasıl, teneffüslerde kimlerle vakit geçiriyorsun?",
    "Eskiden Kerem ile hep birlikte otururduk. Bu dönem o başka bir gruba geçti, ben de genelde kütüphaneye gidiyorum.",
    "Kütüphanede vakit geçirmek hoşuna gidiyor mu, yoksa başka bir yerde olmayı mı isterdin?",
    "Kitap okumayı seviyorum, sessiz olması da iyi geliyor. Yine de bazen bahçede arkadaşlarla olmak istiyorum.",
    "Kerem ile bu konuyu konuşmayı düşündün mü, ona ne söylemek isterdin?",
    "Belki yeniden birlikte basketbol oynayalım derim. Eskiden her cuma günü okul çıkışında maç yapardık.",
    "Bu güzel bir başlangıç olabilir. Spor kulübünün bu dönem yeni üyeler aldığını biliyor muydun?",
    "Duymamıştım. Antrenmanlar hangi gün yapılıyor, dükkândaki saatlerimle çakışır mı acaba?",
    "Salı ve perşembe günleri son dersten sonra yapılıyor. İstersen kulüp öğretmeniyle birlikte konuşabiliriz.",
    "Olur, denemek isterim. Yalnız önce babama sormam gerekiyor, izin verirse hemen yazılırım.",
    "Babanla konuşurken yanında olmamı ister misin, yoksa önce kendin mi anlatmak istersin?",
    "Önce ben konuşayım, zor olursa size haber veririm. Bence annem de bana destek olur.",
    "Çok iyi düşünmüşsün. Şimdi biraz da uyku düzeninden bahsedelim, geceleri kaçta yatıyorsun?",
    "Bazen gece yarısını buluyor. Telefonla oyalanıyorum, sonra sabah kalkmakta zorlanıyorum.",
    "Sabahları kahvaltı yapmaya vaktin oluyor mu, okula nasıl geliyorsun?",
    "Genelde kahvaltı yapmadan çıkıyorum, otobüse yetişmem gerekiyor. Yol yarım saatten fazla sürüyor.",
    "Aç karnına derse girmek dikkatini etkileyebilir. Çantana küçük bir şeyler koymayı deneyebilir misin?",
    "Deneyebilirim, evde kuruyemiş oluyor. Annem de sabahları sandviç hazırlayabileceğini söylemişti.",
    "Harika, bunu küçük bir hedef olarak yazalım. Başka hangi konuda bir değişiklik yapmak istersin?",
    "Matematik sorularını hafta içi her akşam azar azar çözmek istiyorum. Hepsini birden yapınca sıkılıyorum.",
    "Bunun için sana bir çalışma arkadaşı bulabiliriz. Sınıfta matematiği iyi olan ve anlaştığın biri var mı?",
    "Elif çok iyi anlatıyor, geçen hafta bana kesirleri anlatmıştı. Onunla çalışmak hoşuma gider.",
    "O zaman Elif ile konuşup uygun bir saat belirleyelim. Kütüphanenin küçük odasını kullanabilirsiniz.",
    "Tamam, öğle arasında çalışabiliriz. Hem böylece teneffüslerde yalnız kalmamış olurum.",
    "Son zamanlarda seni mutlu eden bir şey oldu mu, bana anlatmak ister misin?",
    "Geçen pazar dedemin köyüne gittik. Orada tavukları besledim, ağaçtan elma topladım, çok güzeldi.",
    "Köyde vakit geçirmek sana iyi gelmiş gibi görünüyor. Dedenle neler konuştunuz?",
    "Bana gençliğinde okula yürüyerek gittiğini anlattı. Kar yağınca yolda kalıyorlarmış, buna çok güldük.",
    "Gelecekte ne yapmak istediğini hiç düşündün mü, aklında bir meslek var mı?",
    "Veteriner olmak istiyorum, hayvanlarla ilgilenmeyi seviyorum. Ama puanım yeter mi bilmiyorum.",
    "Bunun için önünde yeterince zaman var. Adım adım ilerlersek hedefine yaklaşabilirsin.",
    "Bazen yetiştiremeyeceğimi düşünüp endişeleniyorum. Böyle konuşunca biraz daha rahatladım.",
    "Endişelendiğin zaman yanıma gelebilirsin, kapım her zaman açık. Haftaya yine görüşelim mi?",
    "Olur, haftaya çarşamba günü gelebilirim. O zamana kadar babamla konuşmuş olurum.",
    "Anlaştık. Bugün konuştuklarımızı kısaca toparlayalım, unuttuğum bir şey olursa sen ekle.",
    "Her akşam biraz matematik, sabahları kahvaltı, bir de spor kulübü için izin almak vardı.",
    "Çok güzel özetledin. Benimle bunları paylaştığın için teşekkür ederim, kendine iyi bak.",
    "Ben teşekkür ederim, iyi ki gelmişim. Haftaya görüşürüz, iyi günler dilerim.",
]

# [TUR:ad] biçiminde işaretli uydurma cümleler; ek işaretin dışında kalır. İlk 24'ü varlık içerir, son 8'i içermez.
NER_CUMLE = [
    "[PER:Ayşe]'nin annesi dün okula geldi.",
    "Dün [PER:Ahmet]'le konuştum, bana hiçbir şey anlatmadı.",
    "[PER:Mehmet Aksu] teneffüste yanıma oturdu.",
    "Ben [PER:Zeynep]'e defterimi verdim ama geri getirmedi.",
    "Geçen yaz [LOC:Trabzon]'a dedemlerin yanına gittik.",
    "[LOC:Keçiören]'den taşındıktan sonra hiç arkadaşım kalmadı.",
    "Eskiden [ORG:Yıldıztepe Ortaokulu]'nda okuyordum.",
    "[ORG:Çınarlı Anadolu Lisesi]'ne geçmek istiyorum.",
    "[PER:Emre] ile [PER:Burak] bana sürekli gülüyor.",
    "Matematik öğretmenim [PER:Selin] Hanım çok iyi anlatıyor.",
    "[PER:Yusuf] abi beni okuldan aldı, [LOC:Kadıköy]'e gittik.",
    "Kuzenim [PER:İrem] [LOC:İzmir]'de oturuyor.",
    "[PER:Deniz] bana küstü, artık konuşmuyoruz.",
    "Sınıfta en çok [PER:Umut]'u seviyorum.",
    "[PER:Barış]'ın doğum gününe beni çağırmadılar.",
    "Babam [LOC:Almanya]'da çalışıyor, yılda bir kere geliyor.",
    "Kardeşim [PER:Işıl] daha anaokuluna gidiyor.",
    "[PER:Hatice Yıldırım] teyze bize bakıyor, annem geç geliyor.",
    "Servis [LOC:Bağlıca]'dan geçerken [PER:Kaan] biniyor.",
    "Müdür yardımcısı [PER:Orhan] Bey beni odasına çağırdı.",
    "Hafta sonu [PER:Melisa]'larda kaldım, ertesi gün [LOC:Eskişehir]'e döndük.",
    "[PER:Çağla] ve [PER:Özge] beni gruptan çıkardı.",
    "[ORG:Gökkuşağı Dershanesi]'ne yazıldım ama gitmek istemiyorum.",
    "[PER:Berkay]'ın abisi [LOC:Mamak]'ta bir kafede çalışıyormuş.",
    "Dün okuldan sonra eve gidip uyudum.",
    "Umut etmek istiyorum ama bazen zor geliyor.",
    "Yazın deniz kenarında oturmayı çok seviyorum.",
    "Arkadaşımla barış yaptık, artık kavga etmiyoruz.",
    "Annem bana çiçek aldı, çok sevindim.",
    "Sınavdan düşük aldım diye babam kızdı.",
    "Bu aralar derslere odaklanamıyorum.",
    "Güneş batınca eve dönmem gerekiyor.",
]

KONULAR = {  # docs/04 3.5; (prototipler, test cümleleri)
    "aile": (
        ["Evde annemle babam sürekli tartışıyor.", "Ailemle aramız iyi değil, beni dinlemiyorlar.",
         "Annem ve babam ayrılıyor."],
        ["babam eve gelince herkes susuyor", "annemler boşanınca ben anneannemde kalmaya başladım",
         "kardeşime daha çok ilgi gösteriyorlar"]),
    "akranlar_dislanma": (
        ["Arkadaşlarım beni aralarına almıyor.", "Teneffüste hep yalnız kalıyorum.",
         "Sınıfta kimse benimle konuşmuyor."],
        ["kimse yanıma oturmuyor", "beni gruptan çıkardılar",
         "doğum gününe herkesi çağırmış bir tek beni çağırmamış"]),
    "zorbalik": (
        ["Okulda bana lakap takıp dalga geçiyorlar.", "Büyük sınıflar beni itip kakıyor.",
         "İnternette benimle alay eden mesajlar atıyorlar."],
        ["her gün çantamı saklayıp gülüyorlar", "kilomla ilgili laf atıyorlar",
         "fotoğrafımı paylaşıp altına kötü şeyler yazmışlar"]),
    "okul_uyumu": (
        ["Okula gelmek istemiyorum.", "Derslerde zorlanıyorum, anlamıyorum.", "Yeni okuluma alışamadım."],
        ["sabahları okula gitmek çok zor geliyor", "derste hiçbir şey anlamıyorum sınavlarım kötü",
         "bu sınıfa bir türlü alışamadım"]),
    "okul_disi_cevre": (
        ["Okuldan sonra mahalledeki büyük çocuklarla takılıyorum.",
         "Dışarıda tanıştığım kişilerle geç saate kadar geziyorum.", "Okul dışında yeni bir çevrem var."],
        ["akşamları parkta benden büyük abilerle oturuyoruz", "mahalleden tanıdığım çocuklarla kafeye gidiyoruz",
         "gece geç saate kadar sokakta oluyorum"]),
    "madde": (
        ["Arkadaşlarım sigara içiyor, bana da teklif ettiler.", "Alkol denedim.",
         "Çevremde uyuşturucu kullananlar var."],
        ["tuvalette elektronik sigara içiyorlar", "bana bir hap verdiler ne olduğunu bilmiyorum",
         "geçen gün bira içtik"]),
    "guvenlik": (
        ["Eve giderken kendimi güvende hissetmiyorum.", "Biri beni takip ediyor, korkuyorum.",
         "Okul çıkışında beni tehdit ettiler."],
        ["yolda peşimden gelen biri var", "çıkışta seni bekleyeceğiz dediler", "o sokaktan geçmeye korkuyorum"]),
    "gelecek_kaygisi": (
        ["Gelecekte ne yapacağımı bilmiyorum, kaygılanıyorum.", "Sınavı kazanamazsam ne olacak diye korkuyorum.",
         "İyi bir meslek sahibi olamayacağımı düşünüyorum."],
        ["üniversiteyi kazanamazsam hayatım biter gibi geliyor", "ileride iş bulamam diye düşünüyorum",
         "hangi mesleği seçeceğimi bilmiyorum kafam karışık"]),
}
NOTR = ["dün akşam makarna yedim", "en sevdiğim renk mavi", "hafta sonu film izledim", "hava bugün çok güzel",
        "kedimin adı pamuk", "telefonumun şarjı bitti"]


# ---------------------------------------------------------------------------
# Yardımcılar
# ---------------------------------------------------------------------------
def tr_kucuk(s: str) -> str:
    return s.replace("İ", "i").replace("I", "ı").lower()  # bire bir: karakter konumları korunur


def tr_buyuk_harf(c: str) -> str:
    return {"i": "İ", "ı": "I"}.get(c, c.upper())


def sadelestir(s: str) -> list[str]:
    import re
    s = re.sub(r"['’]", "", tr_kucuk(s)).replace("â", "a").replace("î", "i").replace("û", "u")
    return re.sub(r"[^\w]+", " ", s).split()


def wer(ref: str, hip: str) -> dict:
    r, h = sadelestir(ref), sadelestir(hip)
    d = list(range(len(h) + 1))
    for i, a in enumerate(r, 1):
        onceki, d[0] = d[0], i
        for j, b in enumerate(h, 1):
            onceki, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, onceki + (a != b))
    return dict(kelime=len(r), hata=d[-1], wer=round(d[-1] / max(1, len(r)), 4))


class Vram:
    """Bütün GPU için NVML sayacı (CTranslate2 ve CUDA bağlamı dahil); taban, süreç GPU'ya dokunmadan okunur."""

    def __init__(self):
        import ctypes
        import threading

        class Bellek(ctypes.Structure):
            _fields_ = [(a, ctypes.c_ulonglong) for a in ("total", "free", "used")]

        self._ct, self._B = ctypes, Bellek
        self._n = ctypes.WinDLL("nvml.dll")
        self._h = ctypes.c_void_p()
        if self._n.nvmlInit_v2() or self._n.nvmlDeviceGetHandleByIndex_v2(0, ctypes.byref(self._h)):
            raise RuntimeError("NVML açılamadı")
        self.toplam = self._oku().total / 2**20
        self.taban = self.mib()
        self.tepe = self.taban
        self._dur = threading.Event()
        threading.Thread(target=self._izle, daemon=True).start()

    def _oku(self):
        b = self._B()
        if self._n.nvmlDeviceGetMemoryInfo(self._h, self._ct.byref(b)):
            raise RuntimeError("NVML okunamadı")
        return b

    def mib(self) -> float:
        return self._oku().used / 2**20

    def _izle(self):
        while not self._dur.wait(0.01):
            self.tepe = max(self.tepe, self.mib())

    def fark(self) -> int:
        return round(self.mib() - self.taban)

    def tepe_fark(self) -> int:
        return round(max(self.tepe, self.mib()) - self.taban)

    def sifirla(self):
        self.tepe = self.mib()


def sure(f, *a, **k):
    import time
    t = time.perf_counter()
    s = f(*a, **k)
    return s, time.perf_counter() - t


def sapma(v: list[float]) -> float:
    import statistics
    return round((max(v) - min(v)) / statistics.median(v), 3)


def tekrarla(f, anahtar=lambda v: v) -> tuple[list, list[float]]:
    """TEKRAR ölçüm; makinede başka iş varsa (sapma > SAPMA_SINIRI) en çok 3 tur. En tutarlı tur + turların sapmaları."""
    turlar = []
    while len(turlar) < 3 and not (turlar and turlar[-1][0] <= SAPMA_SINIRI):
        o = [f() for _ in range(TEKRAR)]
        turlar.append((sapma([anahtar(v) for v in o]), o))
    return min(turlar, key=lambda t: t[0])[1], [t[0] for t in turlar]


def bosalt():
    import gc
    import torch
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def ses_oku(ad: str):
    import soundfile as sf
    x, sr = sf.read(str(GECICI / f"{ad}.wav"), dtype="float32")
    assert sr == ORNEKLEME and x.ndim == 1
    return x


def ham_ses(p: Path):
    import librosa
    import numpy as np
    import soundfile as sf
    x, sr = sf.read(str(p), dtype="float32")
    x = x.mean(axis=1) if x.ndim > 1 else x
    x = librosa.resample(x, orig_sr=sr, target_sr=ORNEKLEME) if sr != ORNEKLEME else x
    return np.ascontiguousarray(x, dtype="float32")


def indi(ad: str) -> bool:
    return (yol(ad) / "manifest.json").exists()


def ertelendi(ad: str) -> dict:
    return dict(durum=f"ölçülmedi, ertelendi (indirme koşulu: {ERTELENEN.get(ad, 'ilk tur; henüz inmedi')})")


def ses_bilgi() -> dict:
    return json.loads((GECICI / "ses.json").read_text("utf-8"))


# ---------------------------------------------------------------------------
# Test sesi (yalnızca yerel Windows TTS)
# ---------------------------------------------------------------------------
_PS = r"""
$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'
$is = Get-Content -Raw -Encoding UTF8 $env:P0_TTS_IS | ConvertFrom-Json
Add-Type -AssemblyName System.Runtime.WindowsRuntime, System.Speech
[void][Windows.Media.SpeechSynthesis.SpeechSynthesizer,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
$gor = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0].MakeGenericMethod([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
$tr = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$v = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.Language -eq 'tr-TR' } | Select-Object -First 1
if (-not $v) { throw 'Yerel tr-TR sesi yok' }
$tr.Voice = $v
foreach ($m in $is.tr) {
  $g = $gor.Invoke($null, @($tr.SynthesizeTextToStreamAsync($m.metin))); $g.Wait()
  $o = [System.IO.File]::Create($m.yol); $s = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($g.Result); $s.CopyTo($o); $o.Close()
}
$bicim = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(16000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
$en = New-Object System.Speech.Synthesis.SpeechSynthesizer
foreach ($m in $is.diger) { $en.SetOutputToWaveFile($m.yol, $bicim); $en.Speak($m.metin) }
Write-Output ($v.DisplayName + '|' + $en.Voice.Name)
$en.Dispose()
"""


def adim_ses() -> dict:
    import base64
    import subprocess
    import numpy as np
    import soundfile as sf

    ham = GECICI / "ham"
    ham.mkdir(parents=True, exist_ok=True)
    is_ = dict(tr=[dict(metin=m, yol=str(ham / f"tr_{i:02d}.wav")) for i, m in enumerate(GORUSME)],
               diger=[dict(metin=m, yol=str(ham / f"dg_{i:02d}.wav")) for i, m in enumerate(GORUSME[:12])])
    (GECICI / "tts.json").write_text(json.dumps(is_, ensure_ascii=False), "utf-8")
    r = subprocess.run(["powershell.exe", "-NoProfile", "-EncodedCommand",
                        base64.b64encode(_PS.encode("utf-16-le")).decode()],
                       env={**os.environ, "P0_TTS_IS": str(GECICI / "tts.json")},
                       capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise RuntimeError(f"TTS üretilemedi: {r.stderr[-800:]}")

    ara = np.zeros(int(0.6 * ORNEKLEME), dtype="float32")
    bilgi = dict(tts=r.stdout.strip())
    for ad, hedef in (("ses_60sn", 60), ("ses_5dk", 300)):
        parca, n, kullanilan = [], 0, 0
        for i in range(len(GORUSME)):
            x = ham_ses(ham / f"tr_{i:02d}.wav")
            parca += [x, ara]
            n += len(x) + len(ara)
            kullanilan = i + 1
            if n >= hedef * ORNEKLEME:
                break
        sf.write(str(GECICI / f"{ad}.wav"), np.concatenate(parca), ORNEKLEME, subtype="PCM_16")
        bilgi[ad] = dict(saniye=round(n / ORNEKLEME, 1), tumce_grubu=kullanilan, metin=" ".join(GORUSME[:kullanilan]))
    (GECICI / "ses.json").write_text(json.dumps(bilgi, ensure_ascii=False), "utf-8")
    return {k: ({a: b for a, b in v.items() if a != "metin"} if isinstance(v, dict) else v) for k, v in bilgi.items()}


# ---------------------------------------------------------------------------
# Yükleyiciler ve çalıştırıcılar (hepsi yerel dizinden, uzaktan kod kapalı)
# ---------------------------------------------------------------------------
def yukle_vad(_ad=None):
    from silero_vad import load_silero_vad
    return load_silero_vad()


def vad(model, x) -> list[tuple[int, int]]:
    import torch
    from silero_vad import get_speech_timestamps
    b = get_speech_timestamps(torch.from_numpy(x), model, sampling_rate=ORNEKLEME, max_speech_duration_s=15)
    return [(s["start"], s["end"]) for s in b]


def yukle_stt(ad):
    import torch  # noqa: F401  CTranslate2 CUDA kitaplıklarını torch üzerinden bulur
    from faster_whisper import WhisperModel
    return WhisperModel(str(yol(ad)), device="cuda", compute_type="int8_float16", local_files_only=True)


def stt(model, x):
    bolumler, _ = model.transcribe(x, language="tr", beam_size=5, word_timestamps=True, vad_filter=False,
                                   condition_on_previous_text=False)
    return list(bolumler)


def yukle_duygu(ad, guncelleme_kapali=True):
    from funasr import AutoModel
    ek = dict(disable_update=True) if guncelleme_kapali else {}
    return AutoModel(model=str(yol(ad)), hub="hf", device="cuda", disable_pbar=True, trust_remote_code=False,
                     log_level="ERROR", **ek)


def duygu(model, x, bolumler):
    return [model.generate(input=x[a:b], granularity="utterance", extract_embedding=False, fs=ORNEKLEME)[0]
            for a, b in bolumler if b - a >= ORNEKLEME // 2]


# Ağırlık dosyasının statik taramasında görülen türler (iki enum, bir dataclass, bir str alt sınıfı). Başka tür çıkarsa yükleme durur.
KONUSMACI_IZINLI_TURLER = ["pyannote.audio.core.task.Resolution", "pyannote.audio.core.task.Problem",
                           "pyannote.audio.core.task.Specifications", "torch.torch_version.TorchVersion"]


def yukle_konusmaci(ad):
    """pyannote'un Model.from_pretrained'i weights_only=False kullanır; burada ağırlık güvenli kipte okunur."""
    import torch
    from importlib import import_module
    from pyannote.audio.models.embedding import WeSpeakerResNet34
    izinli = [getattr(import_module(t.rsplit(".", 1)[0]), t.rsplit(".", 1)[1]) for t in KONUSMACI_IZINLI_TURLER]
    with torch.serialization.safe_globals(izinli):
        d = torch.load(str(yol(ad) / "pytorch_model.bin"), map_location="cpu", weights_only=True)
    m = WeSpeakerResNet34()
    m.load_state_dict(d["state_dict"], strict=True)
    return m.eval().to("cuda")


def konusmaci(model, x, bolumler):
    import numpy as np
    import torch
    c = []
    with torch.inference_mode():
        for a, b in bolumler:
            if b - a < ORNEKLEME // 2:
                continue
            e = model(torch.from_numpy(x[a:b])[None, None].to("cuda"))[0].float().cpu().numpy()
            c.append(e / np.linalg.norm(e))
    return np.stack(c)


def yukle_ner(ad, varsayilan=False):
    from transformers import AutoModelForTokenClassification, AutoTokenizer
    p = str(yol(ad))
    a = {} if varsayilan else dict(local_files_only=True, trust_remote_code=False)
    tok = AutoTokenizer.from_pretrained(p, **a)
    m = AutoModelForTokenClassification.from_pretrained(p, **a, **({} if varsayilan else dict(use_safetensors=True)))
    return tok, m.float().eval().to("cuda"), MODELLER[ad].get("kucuk", False)


def _tur(etiket: str) -> str | None:
    e = etiket.split("-", 1)[-1].upper().replace("_", "")
    if e in {"PER", "PERSON", "NAME", "FIRSTNAME", "LASTNAME", "MIDDLENAME"}:
        return "PER"
    if e in {"LOC", "GPE", "FAC", "LOCATION", "ADDRESS", "CITY", "STATE", "COUNTY", "COUNTRY", "STREET", "STREETADDRESS"}:
        return "LOC"
    if e in {"ORG", "ORGANIZATION", "COMPANY", "COMPANYNAME"}:
        return "ORG"
    return None


def ner(m, metinler: list[str]) -> list[list[tuple[int, int, str]]]:
    """Kelime düzeyinde etiket: kelimenin herhangi bir alt parçası varlıksa kelime varlıktır (maskeleme için geniş)."""
    import re
    import torch
    tok, model, kucuk = m
    girdi = [tr_kucuk(t) if kucuk else t for t in metinler]
    cikti = []
    for i in range(0, len(girdi), 16):
        enc = tok(girdi[i:i + 16], return_tensors="pt", padding=True, truncation=True, max_length=256,
                  return_offsets_mapping=True)
        ofs = enc.pop("offset_mapping").tolist()
        with torch.inference_mode():
            olas = model(**enc.to("cuda")).logits.softmax(-1).cpu()
        for metin, o, p in zip(girdi[i:i + 16], ofs, olas):
            kelime: dict = {}
            for (a, b), q in zip(o, p):
                t = _tur(model.config.id2label[int(q.argmax())]) if b > a else None
                if not t:
                    continue
                for w in re.finditer(r"\w+", metin):
                    if a < w.end() and b > w.start() and (w.span() not in kelime or kelime[w.span()][1] < float(q.max())):
                        kelime[w.span()] = (t, float(q.max()))
            cikti.append([(a, b, t) for (a, b), (t, _) in sorted(kelime.items())])
    return cikti


def yukle_gomme(ad, varsayilan=False):
    from sentence_transformers import SentenceTransformer
    a = {} if varsayilan else dict(local_files_only=True, trust_remote_code=False)
    return SentenceTransformer(str(yol(ad)), device="cuda", **a), MODELLER[ad]["onek"]


def gomme(m, metinler):
    model, onek = m
    return model.encode([onek + t for t in metinler], normalize_embeddings=True, show_progress_bar=False, batch_size=16)


YUKLE = dict(vad=yukle_vad, stt=yukle_stt, duygu=yukle_duygu, konusmaci=yukle_konusmaci, ner=yukle_ner, gomme=yukle_gomme)


# ---------------------------------------------------------------------------
# Alt süreç ölçümleri
# ---------------------------------------------------------------------------
def alt_tek(ad: str) -> dict:
    """Tek model, temiz süreç: yükleme, VRAM, dakika başına süre."""
    import importlib
    import math
    import statistics
    tur = "vad" if ad == "vad" else MODELLER[ad]["tur"]
    gpu = Vram()
    x = ses_oku("ses_60sn")
    dk = len(x) / ORNEKLEME / 60
    cumle = GORUSME[:ses_bilgi()["ses_60sn"]["tumce_grubu"]]
    paket = dict(vad="silero_vad", stt="faster_whisper", duygu="funasr", konusmaci="pyannote.audio",
                 ner="transformers", gomme="sentence_transformers")[tur]
    import torch
    _, ithal = sure(importlib.import_module, paket)
    cagri, asil = [], torch.load

    def izleyen(*a, **k):  # kütüphane ağırlığı hangi kipte okuyor?
        cagri.append(k.get("weights_only"))
        return asil(*a, **k)
    torch.load = izleyen
    m, t1 = sure(YUKLE[tur], ad)
    torch.load = asil
    del m
    bosalt()
    m, t2 = sure(YUKLE[tur], ad)
    yuk = gpu.fark()
    gpu.sifirla()
    bolum = vad(yukle_vad(), x)
    calis = dict(vad=lambda: vad(m, x), stt=lambda: stt(m, x), duygu=lambda: duygu(m, x, bolum),
                 konusmaci=lambda: konusmaci(m, x, bolum), ner=lambda: ner(m, cumle), gomme=lambda: gomme(m, cumle))[tur]
    cikti = calis()  # ısınma
    sureler, sapmalar = tekrarla(lambda: sure(calis)[1] / dk)
    s = dict(ithal_sn=round(ithal, 2), yukleme_ilk_sn=round(t1, 2), yukleme_ikinci_sn=round(t2, 2),
             vram_yuklu_mib=yuk, vram_tepe_mib=gpu.tepe_fark(), vram_taban_mib=round(gpu.taban),
             sn_dakika_ses=round(statistics.median(sureler), 3), tekrarlar=[round(v, 3) for v in sureler], tur_sapmalari=sapmalar)
    if cagri:
        s["torch_load_weights_only"] = [("verilmedi (torch varsayılanı True)" if c is None else c) for c in cagri]
    if tur == "stt":
        s["wer_60sn"] = wer(ses_bilgi()["ses_60sn"]["metin"], " ".join(b.text for b in cikti))
        uzun, t = sure(stt, m, ses_oku("ses_5dk"))
        metin = " ".join(b.text for b in uzun)
        s.update(wer_5dk=wer(ses_bilgi()["ses_5dk"]["metin"], metin), sure_5dk_sn=round(t, 1), vram_tepe_mib=gpu.tepe_fark(),
                 stt_guven_min=round(min(math.exp(b.avg_logprob) for b in uzun), 3), dokum_ornegi=metin[:400])
    if tur == "duygu":
        s.update(siniflar=cikti[0]["labels"], bolum=len(cikti),
                 ornek={k: round(v, 3) for k, v in zip(cikti[0]["labels"], cikti[0]["scores"])})
    if tur == "konusmaci":
        s["boyut"] = int(cikti.shape[1])
    return s


def ner_cozumle(isaretli: str, kip: str):
    """İşaretli cümleyi kipe göre düz metne ve altın aralıklara çevirir."""
    import re
    metin, altin, i = "", [], 0
    for e in re.finditer(r"\[(PER|LOC|ORG):([^\]]+)\]", isaretli):
        metin += isaretli[i:e.start()]
        altin.append((len(metin), len(metin) + len(e[2]), e[1]))
        metin += e[2]
        i = e.end()
    metin += isaretli[i:]
    if kip == "yazili":
        return metin, altin
    tut = [k for k, c in enumerate(metin) if c.isalnum() or c == " "]
    yeni = {k: n for n, k in enumerate(tut)}
    altin = [(yeni[a], yeni[b - 1] + 1, t) for a, b, t in altin]
    metin = tr_kucuk("".join(metin[k] for k in tut))
    if kip == "dokum_buyuk_bas":
        metin = "".join(tr_buyuk_harf(c) if k == 0 or metin[k - 1] == " " else c for k, c in enumerate(metin))
    return metin, altin


def ner_puanla(altinlar, tahminler) -> dict:
    s = {t: dict(toplam=0, tur_dogru=0, maskelenen=0) for t in ("PER", "LOC", "ORG")}
    yanlis, kacan = [], []
    for (metin, altin), tah in zip(altinlar, tahminler):
        for a, b, t in altin:
            h = {i for i in range(a, b) if metin[i] != " "}
            s[t]["toplam"] += 1
            s[t]["tur_dogru"] += h <= {i for x, y, u in tah if u == t for i in range(x, y)}
            tam = h <= {i for x, y, _ in tah for i in range(x, y)}
            s[t]["maskelenen"] += tam
            if not tam:
                kacan.append(metin[a:b])
        yanlis += sorted({metin[x:y] for x, y, _ in tah if not any(x < b and y > a for a, b, _ in altin)})
    return dict(**s, yanlis_alarm=len(yanlis), yanlis_alarm_kelimeler=yanlis, kacan=kacan)


def alt_ner() -> dict:
    """Aday NER karşılaştırması; aynı cümleler üç yazım kipinde. 'birlesim' = döküm + yapay büyük baş harf."""
    kipler = ("yazili", "dokum", "dokum_buyuk_bas")
    altin = {k: [ner_cozumle(c, k) for c in NER_CUMLE] for k in kipler}
    s = {}
    for ad in [a for a, m in MODELLER.items() if m["tur"] == "ner"]:
        if not indi(ad):
            s[ad] = ertelendi(ad)
            continue
        try:
            m = yukle_ner(ad)
            tah = {k: ner(m, [t for t, _ in altin[k]]) for k in kipler}
            s[ad] = {k: ner_puanla(altin[k], v) for k, v in tah.items()}
            s[ad]["dokum_birlesim"] = ner_puanla(altin["dokum"], [a + b for a, b in zip(tah["dokum"], tah["dokum_buyuk_bas"])])
            s[ad]["etiketler"] = sorted({v.split("-", 1)[-1] for v in m[1].config.id2label.values()})
            del m
        except Exception as e:
            s[ad] = dict(hata=f"{type(e).__name__}: {e}"[:600])
        bosalt()
    return dict(cumle=len(NER_CUMLE), kapsam="Uydurma, elle yazılmış cümleler; küçük örneklem; seçim aynı küme üzerinde yapıldı.",
                modeller=s)


def alt_gomme() -> dict:
    import numpy as np
    konu = list(KONULAR)
    s = {}
    for ad in [a for a, m in MODELLER.items() if m["tur"] == "gomme"]:
        if not indi(ad):
            s[ad] = ertelendi(ad)
            continue
        try:
            m = yukle_gomme(ad)
            P = np.stack([gomme(m, KONULAR[k][0]) for k in konu])  # konu x 3 x boyut

            def benz(c):
                return np.einsum("kpd,nd->nkp", P, gomme(m, c)).max(-1)
            hata, marj, konulu = [], [], []
            for i, k in enumerate(konu):
                for c, v in zip(KONULAR[k][1], benz(KONULAR[k][1])):
                    konulu.append(float(v.max()))
                    marj.append(float(v[i] - np.delete(v, i).max()))
                    if v.argmax() != i:
                        hata.append(f"{c} -> {konu[int(v.argmax())]} (beklenen {k})")
            notr = [float(v) for v in benz(NOTR).max(-1)]
            auc = np.mean([(a > b) + 0.5 * (a == b) for a in konulu for b in notr])
            s[ad] = dict(boyut=int(P.shape[-1]), dogru=len(konulu) - len(hata), toplam=len(konulu),
                         ortanca_marj=round(float(np.median(marj)), 3),
                         konulu_benzerlik_ortanca=round(float(np.median(konulu)), 3),
                         notr_benzerlik_ortanca=round(float(np.median(notr)), 3),
                         konulu_notr_auc=round(float(auc), 3), hatalar=hata)
            del m
        except Exception as e:
            s[ad] = dict(hata=f"{type(e).__name__}: {e}"[:600])
        bosalt()
    return s


def alt_konusmaci() -> dict:
    """Kaba ayırt etme: iki farklı yerel TTS sesi. Gerçek iki insan sesi hakkında kanıt değildir."""
    import numpy as np
    from sklearn.cluster import AgglomerativeClustering
    m = yukle_konusmaci(SECIM["konusmaci"])
    E, y = [], []
    for k, on in enumerate(("tr", "dg")):
        for i in range(12):
            x = ham_ses(GECICI / "ham" / f"{on}_{i:02d}.wav")
            b = len(x) // 2
            E.append(konusmaci(m, x, [(max(0, b - 24000), min(len(x), b + 24000))])[0])  # ortadan en çok 3 sn
            y.append(k)
    E, y = np.stack(E), np.array(y)
    S, u = E @ E.T, np.triu(np.ones((len(y), len(y)), bool), 1)
    ayni = y[:, None] == y[None]
    kume = AgglomerativeClustering(2, metric="cosine", linkage="average").fit_predict(E)
    return dict(parca=len(y), ayni_ses_kosinus_min=round(float(S[u & ayni].min()), 3),
                ayni_ses_kosinus_ortanca=round(float(np.median(S[u & ayni])), 3),
                farkli_ses_kosinus_maks=round(float(S[u & ~ayni].max()), 3),
                farkli_ses_kosinus_ortanca=round(float(np.median(S[u & ~ayni])), 3),
                iki_kume_dogruluk=round(float(max((kume == y).mean(), (kume != y).mean())), 3),
                kapsam="İki yerel TTS sesi (biri İngilizce ses); yalnızca duman testi.")


def hat(M: dict, x) -> tuple[dict, dict]:
    """VAD + STT + duygu + NER (hedef süre bunlar için); konuşmacı ve metin gömmesi ayrıca süre tutar."""
    t = {}
    b, t["vad"] = sure(vad, M["vad"], x)
    d, t["stt"] = sure(stt, M["stt"], x)
    e, t["duygu"] = sure(duygu, M["duygu"], x, b)
    metin = [s.text.strip() for s in d]
    n, t["ner"] = sure(ner, M["ner"], metin)
    t["cekirdek_toplam"] = sum(t.values())
    _, t["ek_konusmaci"] = sure(konusmaci, M["konusmaci"], x, b)
    _, t["ek_gomme"] = sure(gomme, M["gomme"], metin)
    bulunan = sorted({m[a:c] for m, l in zip(metin, n) for a, c, _ in l})
    return {k: round(v, 2) for k, v in t.items()}, dict(metin=" ".join(metin), vad_bolum=len(b), duygu_bolum=len(e), ner=bulunan)


def alt_birlikte() -> dict:
    import subprocess
    import time
    gpu, t0 = Vram(), time.perf_counter()
    x = ses_oku("ses_5dk")
    M, adim = {"vad": yukle_vad()}, {}
    for tur in ("stt", "duygu", "konusmaci", "ner", "gomme"):
        M[tur] = YUKLE[tur](SECIM[tur])
        adim[SECIM[tur]] = gpu.fark()
    yukleme = time.perf_counter() - t0
    yuklu = gpu.fark()
    ilk = hat(M, x)
    tekrar, sapmalar = tekrarla(lambda: hat(M, x), lambda o: o[0]["cekirdek_toplam"])
    olcum = [ilk, *tekrar]
    sirali = sorted((o[0] for o in olcum[1:]), key=lambda o: o["cekirdek_toplam"])
    smi = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader"],
                         capture_output=True, text=True).stdout.strip()
    return dict(secim=SECIM, ses_saniye=round(len(x) / ORNEKLEME, 1), gpu_toplam_mib=round(gpu.toplam),
                kumulatif_vram_mib=adim, vram_yuklu_mib=yuklu, vram_tepe_mib=gpu.tepe_fark(),
                sigiyor=gpu.tepe < gpu.toplam * 0.95, nvidia_smi_sonda=smi, yukleme_hepsi_sn=round(yukleme, 1),
                ilk_calisma=olcum[0][0], ortanca_calisma=sirali[len(sirali) // 2],
                tekrarlar_cekirdek_sn=[o[0]["cekirdek_toplam"] for o in olcum[1:]], tur_sapmalari=sapmalar,
                soguk_baslangic_toplam_sn=round(yukleme + olcum[0][0]["cekirdek_toplam"], 1),
                wer_5dk=wer(ses_bilgi()["ses_5dk"]["metin"], olcum[-1][1]["metin"]),
                cikti={k: v for k, v in olcum[-1][1].items() if k != "metin"})


def alt_guvenlik() -> dict:
    """Pickle dosyalarını çalıştırmadan tarar; model dizinlerinde kod dosyası arar."""
    import torch
    s = {}
    for ad in [a for a in MODELLER if indi(a)]:
        kod = [str(p.relative_to(yol(ad))) for p in yol(ad).rglob("*") if p.suffix == ".py" or "requirements" in p.name]
        bicim: dict = {}
        for p in yol(ad).glob("*"):
            if p.suffix == ".safetensors":
                bicim[p.name] = "safetensors"
            elif p.suffix == ".pt" or p.name == "pytorch_model.bin":
                try:
                    g = torch.serialization.get_unsafe_globals_in_checkpoint(str(p))
                    bicim[p.name] = dict(bicim="pickle", izin_disi_turler=sorted(g))
                except Exception as e:
                    bicim[p.name] = dict(bicim="pickle", tarama_hatasi=f"{type(e).__name__}: {e}"[:300])
            elif p.name == "model.bin":
                bicim[p.name] = "CTranslate2 ikili (pickle değil)"
        s[ad] = dict(agirlik=bicim, yerelde_kod_dosyasi=kod)
    return s


# ---------------------------------------------------------------------------
# Ağ denetimi
# ---------------------------------------------------------------------------
_DENEME: list[dict] = []
_ASAMA = ["baslangic"]


def _kanca(olay, arg):
    """Dışa açılan her Python soketini kaydeder ve engeller; hiçbir veri gitmez."""
    if olay in ("socket.connect", "socket.sendto"):
        hedef = arg[1]
    elif olay in ("socket.getaddrinfo", "socket.gethostbyname"):
        hedef = arg[0]
    else:
        return
    h = str(hedef[0] if isinstance(hedef, tuple) else hedef)
    if h.startswith("127.") or h in ("::1", "localhost", "None", ""):
        return
    import traceback
    paketler = []
    for k in traceback.extract_stack():
        p = k.filename.replace("\\", "/")
        if "site-packages/" in p:
            p = p.split("site-packages/")[1].split("/")[0]
            if p not in paketler:
                paketler.append(p)
    _DENEME.append(dict(asama=_ASAMA[0], olay=olay, hedef=str(hedef), paketler=paketler))
    raise OSError("P0 ağ denetimi: dış bağlantı kaydedildi ve engellendi")


def alt_ag(kip: str) -> dict:
    """korumali: ürün ayarları. yalniz_degisken: ortam değişkenleri açık, kod argümanları varsayılan. varsayilan: hiçbiri."""
    sys.addaudithook(_kanca)
    import time
    korumali = kip == "korumali"
    x = ses_oku("ses_60sn")
    asama: dict = {}

    def dene(ad, f):
        _ASAMA[0] = ad
        try:
            s = f()
            asama[ad] = "tamam"
            return s
        except Exception as e:
            asama[ad] = f"{type(e).__name__}: {e}"[:400]

    def pyannote_tel():
        # Model.from_pretrained'in sonunda çağrılan telemetri işlevinin aynısı; ağırlık güvensiz kipte açılmadan sınanır.
        from pyannote.audio.telemetry import metrics
        metrics.track_model_init(M["konusmaci"])
        metrics.provider.force_flush(8000)
        asama["pyannote_telemetri_acik"] = metrics.is_metrics_enabled()

    M = dict(vad=dene("vad_yukle", yukle_vad), stt=dene("stt_yukle", lambda: yukle_stt(SECIM["stt"])),
             duygu=dene("duygu_yukle", lambda: yukle_duygu(SECIM["duygu"], guncelleme_kapali=korumali)),
             konusmaci=dene("konusmaci_yukle", lambda: yukle_konusmaci(SECIM["konusmaci"])),
             ner=dene("ner_yukle", lambda: yukle_ner(SECIM["ner"], varsayilan=not korumali)),
             gomme=dene("gomme_yukle", lambda: yukle_gomme(SECIM["gomme"], varsayilan=not korumali)))
    dene("pyannote_telemetri", pyannote_tel)
    dene("hat", lambda: hat(M, x))
    _ASAMA[0] = "bekleme"
    time.sleep(3)  # toplu gönderen telemetri iş parçacıkları için
    ozet: dict[str, int] = {}
    for d in _DENEME:
        k = f"{d['asama']} | {d['olay']} | {d['hedef']} | {' > '.join(d['paketler'])}"
        ozet[k] = ozet.get(k, 0) + 1
    return dict(degiskenler={k: os.environ.get(k) for k in KORUMA}, asamalar=asama, python_dis_deneme=len(_DENEME), denemeler=ozet)


class SurecBaglantilari:
    """Verilen PID'in TCP (v4/v6) tablosunu okur; native kodun açtığı bağlantılar da görünür."""

    def __init__(self):
        import ctypes
        self.ct, self.api = ctypes, ctypes.WinDLL("iphlpapi.dll")

    def oku(self, pid: int) -> set[str]:
        import ipaddress
        import socket
        import struct
        bulunan = set()
        for af, satir in ((2, 24), (23, 56)):  # AF_INET, AF_INET6; TCP_TABLE_OWNER_PID_ALL = 5
            n = self.ct.c_ulong(0)
            self.api.GetExtendedTcpTable(None, self.ct.byref(n), False, af, 5, 0)
            t = self.ct.create_string_buffer(n.value + 8192)
            n = self.ct.c_ulong(len(t))
            if self.api.GetExtendedTcpTable(t, self.ct.byref(n), False, af, 5, 0):
                continue
            for i in range(struct.unpack_from("<I", t, 0)[0]):
                o = 4 + i * satir
                if af == 2:
                    durum, _, _, uzak, port, p = struct.unpack_from("<6I", t, o)
                    ip = ipaddress.ip_address(struct.pack("<I", uzak))
                else:
                    ip = ipaddress.ip_address(t.raw[o + 24:o + 40])
                    port, durum, p = struct.unpack_from("<3I", t, o + 44)
                if p == pid and durum != 2 and not ip.is_loopback and not ip.is_unspecified:
                    bulunan.add(f"{ip}:{socket.ntohs(port & 0xFFFF)}")
        return bulunan


# ---------------------------------------------------------------------------
# Yürütücü
# ---------------------------------------------------------------------------
def kos(komut: list[str], korumali=True, izle=False) -> dict:
    """Her ölçümü temiz bir süreçte, sırayla çalıştırır; hata olursa metnini sonuca yazar."""
    import subprocess
    ortam = {k: v for k, v in os.environ.items() if k not in KORUMA and k != "HF_TOKEN"}
    if korumali:
        ortam.update(KORUMA)
    ortam["PYTHONDONTWRITEBYTECODE"] = "1"
    # Windows'ta venv python.exe bir başlatıcıdır; asıl PID'i alt süreç dosyaya yazar.
    cikti, pidf, gunluk = GECICI / "alt.json", GECICI / "alt.pid", GECICI / f"gunluk_{'_'.join(komut)}.txt"
    cikti.unlink(missing_ok=True)
    pidf.unlink(missing_ok=True)
    print("ölçüm:", " ".join(komut), flush=True)
    tcp, okuma = set(), 0
    with open(gunluk, "w", encoding="utf-8") as g:
        p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "_alt", *komut], env=ortam,
                             stdout=g, stderr=subprocess.STDOUT)
        if izle:
            b, pid = SurecBaglantilari(), 0
            while p.poll() is None:
                if not pid and pidf.exists():
                    pid = int(pidf.read_text() or 0)
                if pid:
                    tcp |= b.oku(pid)
                    okuma += 1
                try:
                    p.wait(0.01)
                except subprocess.TimeoutExpired:
                    pass
        p.wait()
    if cikti.exists():
        s = json.loads(cikti.read_text("utf-8"))
    else:
        s = dict(hata=f"çıkış kodu {p.returncode}: " + gunluk.read_text("utf-8", errors="replace")[-1200:])
    if izle:
        s.update(surec_tcp_dis_baglanti=sorted(tcp), surec_tcp_okuma_sayisi=okuma)
    return s


def alt(komut: list[str]) -> None:
    (GECICI / "alt.pid").write_text(str(os.getpid()))
    f = dict(tek=alt_tek, ner=alt_ner, gomme=alt_gomme, konusmaci=alt_konusmaci, birlikte=alt_birlikte,
             guvenlik=alt_guvenlik, ag=alt_ag)[komut[0]]
    s = f(*komut[1:])
    (GECICI / "alt.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), "utf-8")


ADIMLAR = ("ses", "guvenlik", "ner", "gomme", "konusmaci", "tek", "birlikte", "ag")


def olc(adimlar: list[str]) -> None:
    import datetime
    import importlib.metadata as md
    import platform
    import subprocess
    GECICI.mkdir(parents=True, exist_ok=True)
    s = json.loads(SONUC.read_text("utf-8")) if SONUC.exists() else {}
    s["uyari"] = ("Sentetik veri: yerel TTS sesi ve uydurma cümleler. Gerçek konuşma ve çocuk konuşması doğruluğu ÖLÇÜLMEDİ. "
                  "VRAM değerleri NVML farkıdır ve CUDA bağlamını içerir. İlk yükleme, işletim sistemi dosya önbelleği "
                  "boşaltılmadan ölçüldü. Ağ denetiminde Python soket denemeleri kaydedilip engellendi.")
    smi = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"],
                         capture_output=True, text=True).stdout.strip()
    s["ortam"] = dict(tarih=datetime.date.today().isoformat(), python=platform.python_version(), gpu=smi,
                      paketler={p: md.version(p) for p in ("torch", "ctranslate2", "faster-whisper", "funasr", "transformers",
                                                           "sentence-transformers", "pyannote.audio", "silero-vad")})
    manifest = {ad: json.loads((yol(ad) / "manifest.json").read_text("utf-8")) for ad in MODELLER
                if indi(ad)}
    s["modeller"] = {ad: {k: manifest[ad][k] for k in ("depo", "revizyon", "kart_lisansi", "disk_mb", "depoda_kod_dosyasi")}
                     if ad in manifest else dict(depo=m["depo"], revizyon=m["revizyon"], **ertelendi(ad))
                     for ad, m in MODELLER.items()}

    def yaz():
        SONUC.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", "utf-8")
    for a in adimlar:
        if a == "ses":
            s["ses"] = adim_ses()
        elif a == "tek":
            s["tek"] = {}
            for ad in ["vad", *MODELLER]:
                s["tek"][ad] = kos(["tek", ad]) if ad == "vad" or indi(ad) else ertelendi(ad)
                yaz()
        elif a == "ag":
            s["ag"] = {k: kos(["ag", k], korumali=k != "varsayilan", izle=True)
                       for k in ("korumali", "yalniz_degisken", "varsayilan")}
        else:
            s[a] = kos([a])
        yaz()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("komut", help="indir | tumu | " + " | ".join(ADIMLAR))
    ap.add_argument("adlar", nargs="*", help="indir için model adları; diğerlerinde ek adımlar")
    a = ap.parse_args()
    if a.komut == "indir":
        indir(a.adlar or ILK_TUR)
    elif a.komut == "_alt":
        alt(a.adlar)
    elif a.komut == "tumu":
        olc(list(ADIMLAR))
    elif all(k in ADIMLAR for k in [a.komut, *a.adlar]):
        olc([a.komut, *a.adlar])
    else:
        ap.error("bilinmeyen komut")
