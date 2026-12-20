"""Yerel modellerle çalışan gerçek adaptörler (ADR-047, ADR-049).

Modeller yalnızca MODEL_DIZINI altından, ağa çıkmadan yüklenir. Ağır kitaplıklar sınıf kurulurken içe
aktarılır; mock kipte bu dosya hiç açılmaz.
"""

from __future__ import annotations

import hashlib
import logging
import os
import re
from collections.abc import Sequence
from importlib import import_module
from pathlib import Path
from typing import Literal

import numpy as np

# Kitaplıklar içe aktarılmadan önce: indirme, telemetri ve sürüm denetimi kapalı.
os.environ.update(HF_HUB_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1", PYANNOTE_METRICS_ENABLED="false")

from .diarization import KonusmaciBolumu, KonusmaciGommesi, KonusmaciSonucu  # noqa: E402
from .duygu import DUYGU_SINIFLARI, AkustikBolum, AkustikSinyal, bolumleri_dogrula  # noqa: E402
from .gomme import GommeSonucu, metin_guveni  # noqa: E402
from .ner import NerSonucu, Varlik  # noqa: E402
from .ortak import ORNEKLEME_HIZI, AdaptorAyari, AdaptorDurumu, AdaptorYuklenemedi, Ses, ortusme, ses_dogrula  # noqa: E402
from .stt import Kelime, SttBolumu, SttSonucu, guven_hesapla  # noqa: E402
from .vad import VadBolumu, VadSonucu, bolum_yap  # noqa: E402

BILGE = "BILGEM-AI/Bilge-embedding-1B"
# Model adı -> MODEL_DIZINI altındaki klasör
KLASORLER = {
    "large-v3": "stt_large_v3",
    "emotion2vec/emotion2vec_plus_large": "duygu_large",
    "pyannote/wespeaker-voxceleb-resnet34-LM": "konusmaci_wespeaker",
    "saribasmetehan/bert-base-turkish-uncased-ner": "ner_saribas_uncased",
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2": "gomme_minilm",
    BILGE: "bilge_embedding_1b",
}
# Bilge kendi Python dosyasıyla gelir. Yalnızca okunup onaylanan bu sürümü çalışır (ADR-049).
BILGE_KOD_OZETI = "483ac5fc0d47cb4dc453757f52f9d90fb945d217547b2b1b1f52b9d94a141220"


class GercekTemeli:
    bilesen = ""
    varsayilan_model = ""

    def __init__(self, ayar: AdaptorAyari) -> None:
        self._cihaz = ayar.cihaz
        self._model_adi = ayar.model or self.varsayilan_model
        kok = Path(ayar.model_dizini) if ayar.model_dizini else None
        klasor = KLASORLER.get(self._model_adi, "") if self._model_adi else "."
        if kok is None or not klasor or not (kok / klasor).is_dir():
            raise AdaptorYuklenemedi(f"{self.bilesen}: model klasörü bulunamadı ({self._model_adi or 'MODEL_DIZINI'}).")
        try:
            self._yukle(kok / klasor, ayar)
        except Exception as hata:
            raise AdaptorYuklenemedi(f"{self.bilesen}: model yüklenemedi ({type(hata).__name__}: {hata})") from hata

    def _yukle(self, yol: Path, ayar: AdaptorAyari) -> None:
        raise NotImplementedError

    @property
    def model_surumu(self) -> str:
        return self._model_adi

    def durum(self) -> AdaptorDurumu:
        return AdaptorDurumu(self.bilesen, "gercek", self.model_surumu)


def _dilim(ses: Ses, baslangic: float, bitis: float) -> Ses:
    return ses[int(baslangic * ORNEKLEME_HIZI) : int(bitis * ORNEKLEME_HIZI)]


class SileroVad(GercekTemeli):
    bilesen = "vad"

    def _yukle(self, yol: Path, ayar: AdaptorAyari) -> None:
        from silero_vad import load_silero_vad

        self._model = load_silero_vad()

    @property
    def model_surumu(self) -> str:
        return "silero-vad"

    def bol(self, ses: Ses) -> VadSonucu:
        import torch
        from silero_vad import get_speech_timestamps

        sure = ses_dogrula(ses)
        ham = get_speech_timestamps(
            torch.from_numpy(ses), self._model, sampling_rate=ORNEKLEME_HIZI, max_speech_duration_s=15
        )
        bolumler = bolum_yap((b["start"] / ORNEKLEME_HIZI, b["end"] / ORNEKLEME_HIZI, 0.9) for b in ham)
        return VadSonucu(bolumler, round(sure, 3), self.model_surumu)


class WeSpeakerAyirici(GercekTemeli):
    """Bölümlerin ses gömmesini iki kümeye ayırır.

    Rehber örneği verilmediyse ilk konuşan rehber sayılır: görüşmeyi rehber açar.
    """

    bilesen = "diarization"
    varsayilan_model = "pyannote/wespeaker-voxceleb-resnet34-LM"
    _EN_KISA_SN = 0.5
    _KUME_EN_KISA_SN = 1.0
    _TEK_KISI_ESIGI = 0.75  # iki küme merkezi bundan yakınsa kayıtta tek ses vardır
    # Ağırlık dosyasındaki türler; başka tür çıkarsa yükleme durur.
    _IZINLI = (
        "pyannote.audio.core.task.Resolution",
        "pyannote.audio.core.task.Problem",
        "pyannote.audio.core.task.Specifications",
        "torch.torch_version.TorchVersion",
    )

    def _yukle(self, yol: Path, ayar: AdaptorAyari) -> None:
        import torch
        from pyannote.audio.models.embedding import WeSpeakerResNet34

        izinli = [getattr(import_module(t.rpartition(".")[0]), t.rpartition(".")[2]) for t in self._IZINLI]
        with torch.serialization.safe_globals(izinli):
            agirlik = torch.load(str(yol / "pytorch_model.bin"), map_location="cpu", weights_only=True)
        model = WeSpeakerResNet34()
        model.load_state_dict(agirlik["state_dict"], strict=True)
        self._model = model.eval().to(self._cihaz)

    def _gomme(self, ses: Ses) -> np.ndarray:
        import torch

        with torch.inference_mode():
            v = self._model(torch.from_numpy(ses.copy())[None, None].to(self._cihaz))[0].float().cpu().numpy()
        return v / np.linalg.norm(v)

    def gomme_cikar(self, ses: Ses) -> KonusmaciGommesi:
        sure = ses_dogrula(ses)
        return KonusmaciGommesi(self._gomme(ses), min(1.0, sure / 10), self.model_surumu)

    def ayir(
        self, ses: Ses, bolumler: Sequence[VadBolumu], rehber_gommesi: KonusmaciGommesi | None = None
    ) -> KonusmaciSonucu:
        from sklearn.cluster import AgglomerativeClustering

        ses_dogrula(ses)
        yontem = "rehber_ornegi" if rehber_gommesi else "iki_kume"
        gommeler = {
            i: self._gomme(_dilim(ses, b.baslangic, b.bitis))
            for i, b in enumerate(bolumler)
            if b.bitis - b.baslangic >= self._EN_KISA_SN
        }
        uzun = [i for i in gommeler if bolumler[i].bitis - bolumler[i].baslangic >= self._KUME_EN_KISA_SN]
        merkezler = None
        if len(uzun) >= 2:
            x = np.stack([gommeler[i] for i in uzun])
            kume = AgglomerativeClustering(2, metric="cosine", linkage="average").fit_predict(x)
            m = np.stack([x[kume == k].mean(axis=0) for k in (0, 1)])
            m /= np.linalg.norm(m, axis=1, keepdims=True)
            if float(m[0] @ m[1]) < self._TEK_KISI_ESIGI:
                merkezler = m
        if merkezler is None:
            tekli = tuple(KonusmaciBolumu(b.baslangic, b.bitis, "bilinmiyor", 0.0, "K0") for b in bolumler)
            return KonusmaciSonucu(tekli, yontem, True, self.model_surumu)

        if rehber_gommesi is not None:
            rehber = int(np.argmax(merkezler @ rehber_gommesi.vektor))
        else:
            rehber = int(np.argmax(merkezler @ gommeler[min(uzun)]))
        sonuc, onceki = [], rehber
        for i, b in enumerate(bolumler):
            if i in gommeler:
                yakinlik = merkezler @ gommeler[i]
                onceki = int(np.argmax(yakinlik))
                guven = min(1.0, 0.5 + abs(float(yakinlik[0] - yakinlik[1])))
            else:
                # Çok kısa ses: önceki konuşmacıya yazılır, güveni sınırda kalır.
                guven = 0.5
            kisi = "rehber" if onceki == rehber else "ogrenci"
            sonuc.append(KonusmaciBolumu(b.baslangic, b.bitis, kisi, round(guven, 3), f"K{onceki}"))
        return KonusmaciSonucu(tuple(sonuc), yontem, False, self.model_surumu)


def konusmaya_kirp(baslangic: float, bitis: float, bolumler: Sequence[VadBolumu]) -> tuple[float, float]:
    """Whisper, cümlenin ilk kelimesini öncesindeki sessizliğe uzatır; kelime konuşma aralığına kırpılır."""
    baslangic, bitis = float(baslangic), max(float(bitis), float(baslangic) + 0.01)
    en_yakin = max(bolumler, key=lambda b: ortusme(baslangic, bitis, b.baslangic, b.bitis), default=None)
    if en_yakin is None or ortusme(baslangic, bitis, en_yakin.baslangic, en_yakin.bitis) < 0.01:
        return baslangic, bitis
    return max(baslangic, en_yakin.baslangic), min(bitis, en_yakin.bitis)


class WhisperStt(GercekTemeli):
    bilesen = "stt"
    varsayilan_model = "large-v3"

    def _yukle(self, yol: Path, ayar: AdaptorAyari) -> None:
        import torch  # noqa: F401  CTranslate2, CUDA kitaplıklarını torch üzerinden bulur
        from faster_whisper import WhisperModel

        self._model = WhisperModel(
            str(yol), device=self._cihaz, compute_type=ayar.hesap_turu or "int8_float16", local_files_only=True
        )

    def cevir(self, ses: Ses, bolumler: Sequence[VadBolumu]) -> SttSonucu:
        ses_dogrula(ses)
        if not bolumler:
            return SttSonucu((), "tr", self.model_surumu)  # sessizlikte uydurma metin üretmesin
        ham, _ = self._model.transcribe(
            ses, language="tr", beam_size=5, word_timestamps=True, vad_filter=False, condition_on_previous_text=False
        )
        sonuc = tuple(
            SttBolumu(
                b.start,
                b.end,
                b.text.strip(),
                guven_hesapla(b.avg_logprob),
                tuple(Kelime(k.word, *konusmaya_kirp(k.start, k.end, bolumler), k.probability) for k in b.words or ()),
            )
            for b in ham
        )
        return SttSonucu(sonuc, "tr", self.model_surumu)


class Emotion2Vec(GercekTemeli):
    bilesen = "duygu"
    varsayilan_model = "emotion2vec/emotion2vec_plus_large"
    _ADLAR = ("angry", "disgusted", "fearful", "happy", "neutral", "other", "sad", "surprised", "unk")

    def _yukle(self, yol: Path, ayar: AdaptorAyari) -> None:
        logging.disable(logging.INFO)
        from funasr import AutoModel

        self._model = AutoModel(
            model=str(yol), hub="hf", device=self._cihaz, disable_pbar=True, trust_remote_code=False,
            log_level="ERROR", disable_update=True,
        )
        logging.getLogger().setLevel(logging.WARNING)  # FunASR kök günlüğü INFO düzeyine açar
        logging.disable(logging.NOTSET)

    def cozumle(self, ses: Ses, bolumler: Sequence[AkustikBolum]) -> tuple[AkustikSinyal, ...]:
        ses_dogrula(ses)
        bolumleri_dogrula(bolumler)
        return tuple(self._tek(ses, b) for b in bolumler)

    def _tek(self, ses: Ses, b: AkustikBolum) -> AkustikSinyal:
        parca = _dilim(ses, b.baslangic, b.bitis)
        ham = self._model.generate(input=parca, granularity="utterance", extract_embedding=False, fs=ORNEKLEME_HIZI)[0]
        # Etiketler "生气/angry" biçimindedir; sıraya değil ada göre eşlenir.
        puan = {str(e).rpartition("/")[2].strip("<>"): float(p) for e, p in zip(ham["labels"], ham["scores"], strict=True)}
        toplam = sum(puan.values())
        olasiliklar = {s: puan[ad] / toplam for s, ad in zip(DUYGU_SINIFLARI, self._ADLAR, strict=True)}
        sure = b.bitis - b.baslangic
        enerji = 20 * float(np.log10(max(float(np.sqrt(np.mean(np.square(parca)))), 1e-4)))
        return AkustikSinyal(
            baslangic=b.baslangic,
            bitis=b.bitis,
            olasiliklar=olasiliklar,
            guven=max(olasiliklar.values()),
            perde_hz=None,
            hiz_hece_sn=None if b.hece_sayisi is None else round(b.hece_sayisi / sure, 2),
            enerji_db=round(enerji, 1),
            model_surumu=self.model_surumu,
        )


def _tr_kucuk(metin: str) -> str:
    """Harf sayısı değişmez; konumlar özgün metinle aynı kalır."""
    return metin.replace("İ", "i").replace("I", "ı").lower()


class BertNer(GercekTemeli):
    bilesen = "ner"
    varsayilan_model = "saribasmetehan/bert-base-turkish-uncased-ner"
    _TURLER = {"PER": "KISI", "PERSON": "KISI", "LOC": "MEKAN", "GPE": "MEKAN", "FAC": "MEKAN", "ORG": "KURUM"}

    def _yukle(self, yol: Path, ayar: AdaptorAyari) -> None:
        from transformers import AutoModelForTokenClassification, AutoTokenizer

        ortak = {"local_files_only": True, "trust_remote_code": False}
        self._sozcukleyici = AutoTokenizer.from_pretrained(str(yol), **ortak)
        model = AutoModelForTokenClassification.from_pretrained(str(yol), use_safetensors=True, **ortak)
        self._model = model.float().eval().to(self._cihaz)

    def bul(self, metinler: Sequence[str]) -> NerSonucu:
        sonuc: list[tuple[Varlik, ...]] = []
        for i in range(0, len(metinler), 16):
            sonuc += self._grup(metinler[i : i + 16])
        return NerSonucu(tuple(sonuc), self.model_surumu)

    def _grup(self, metinler: Sequence[str]) -> list[tuple[Varlik, ...]]:
        import torch

        girdi = self._sozcukleyici(
            [_tr_kucuk(m) for m in metinler], return_tensors="pt", padding=True, truncation=True, max_length=512,
            return_offsets_mapping=True,
        )
        konumlar = girdi.pop("offset_mapping").tolist()
        with torch.inference_mode():
            olasilik = self._model(**girdi.to(self._cihaz)).logits.softmax(-1).cpu()
        return [self._varliklar(m, k, o) for m, k, o in zip(metinler, konumlar, olasilik, strict=True)]

    def _varliklar(self, metin: str, konumlar: list, olasilik) -> tuple[Varlik, ...]:
        """Kelimenin bir parçası varlıksa kelimenin tamamı varlıktır; yan yana aynı tür birleşir."""
        kelimeler = [k.span() for k in re.finditer(r"\w+", metin)]
        bulunan: dict[tuple[int, int], tuple[str, float]] = {}
        for (bas, son), p in zip(konumlar, olasilik, strict=True):
            etiket = self._model.config.id2label[int(p.argmax())].rpartition("-")[2].upper()
            if son <= bas or etiket not in self._TURLER:
                continue
            for k in kelimeler:
                if bas < k[1] and son > k[0] and bulunan.get(k, ("", 0.0))[1] < float(p.max()):
                    bulunan[k] = (self._TURLER[etiket], float(p.max()))
        sonuc: list[Varlik] = []
        for (bas, son), (tur, guven) in sorted(bulunan.items()):
            if bas and metin[bas - 1] in "'’":
                continue  # kesme işaretinden sonraki ek ad değildir
            onceki = sonuc[-1] if sonuc else None
            if onceki and onceki.tur == tur and metin[onceki.bitis : bas].isspace():
                sonuc[-1] = Varlik(onceki.baslangic, son, metin[onceki.baslangic : son], tur, min(onceki.guven, guven))
            else:
                sonuc.append(Varlik(bas, son, metin[bas:son], tur, guven))
        return tuple(sonuc)


class CumleGomme(GercekTemeli):
    """Bilge-embedding-1B veya MiniLM."""

    bilesen = "gomme"
    varsayilan_model = BILGE

    def _yukle(self, yol: Path, ayar: AdaptorAyari) -> None:
        bilge = self._model_adi == BILGE
        kodlar = list(yol.rglob("*.py"))
        if bilge:
            ozetler = [hashlib.sha256(k.read_bytes()).hexdigest() for k in kodlar]
            if ozetler != [BILGE_KOD_OZETI]:
                raise RuntimeError("model klasöründeki Python dosyası onaylanan sürüm değil")
        import torch
        from sentence_transformers import SentenceTransformer

        # Uydurma 24 cümlede ölçüldü: yanlış konu azalırken doğru konunun çoğu kalıyor (ADR-049).
        self.konu_esigi = 0.7 if bilge else 0.5
        self._model = SentenceTransformer(
            str(yol), device=self._cihaz, local_files_only=True, trust_remote_code=bilge,
            model_kwargs={"dtype": torch.bfloat16} if bilge else {},
        )
        self._istem = "clustering" if bilge else None

    def kodla(self, metinler: Sequence[str], tur: Literal["metin", "sorgu"] = "metin") -> GommeSonucu:
        if not metinler:
            boyut = self._model.get_sentence_embedding_dimension()
            return GommeSonucu(np.zeros((0, boyut), np.float32), (), self.model_surumu)
        vektorler = self._model.encode(
            list(metinler), prompt_name=self._istem, normalize_embeddings=True, show_progress_bar=False, batch_size=16
        )
        return GommeSonucu(
            np.asarray(vektorler, np.float32), tuple(metin_guveni(m) for m in metinler), self.model_surumu
        )
