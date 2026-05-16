"""
tm_engine.py - TuringLab Bölüm 1: Tek Şeritli Turing Makinesi Motoru

Bu modül iki ana sınıf içerir:
  - Configuration : Bir hesaplama adımının anlık görüntüsü
  - RunResult     : tm.run() fonksiyonunun döndürdüğü sonuç nesnesi
  - SingleTapeTM  : Deterministic tek şeritli Turing makinesi

Kullanım:
    from turinglab import SingleTapeTM, RunResult
    tm = SingleTapeTM.from_yaml("machines/binary_increment.yaml")
    result = tm.run("1011", max_steps=1000, verbose=False)
    print(result.accepted, result.final_tape)
"""

from __future__ import annotations

import yaml
from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Yardımcı veri sınıfları
# ---------------------------------------------------------------------------

@dataclass
class Configuration:
    """
    Turing makinesinin bir andaki tam durumunu temsil eder.

    Attributes:
        state         : O andaki durum adı (örn. 'q0', 'q_back')
        tape          : Şeridin string görüntüsü (sadece kayıt amaçlı)
        head_position : Okuma/yazma kafasının şerit üzerindeki konumu (0-tabanlı)
    """

    state: str
    tape: str
    head_position: int


@dataclass
class RunResult:
    """
    SingleTapeTM.run() fonksiyonunun döndürdüğü sonuç nesnesi.

    Attributes:
        accepted      : Makine girdiyi kabul ettiyse True, aksi halde False
        reason        : Durma sebebi — 'accept', 'reject', 'no_transition', 'timeout'
        final_tape    : Makinenin durduğu andaki şerit içeriği
        steps         : Toplam adım sayısı
        history       : Her adımın Configuration nesnesi (0. adım başlangıç)
    """

    accepted: bool
    reason: str
    final_tape: str
    steps: int
    history: list[Configuration] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Ana sınıf: SingleTapeTM
# ---------------------------------------------------------------------------

class SingleTapeTM:
    """
    Deterministic tek şeritli Turing makinesini çalıştıran motor.

    YAML dosyasından yüklenir; run() ile çalıştırılır.

    Attributes:
        name          : Makine adı (YAML'daki 'name' alanı)
        description   : Kısa açıklama
        states        : Tüm durumların listesi
        blank         : Boş sembol (varsayılan: 'B')
        start_state   : Başlangıç durumu
        accept_states : Kabul durumları kümesi
        reject_states : Ret durumları kümesi
        transitions   : {(durum, okunan_sembol): (yazılacak, hareket, sonraki_durum)}
    """

    def __init__(
        self,
        name: str,
        description: str,
        states: list[str],
        blank: str,
        start_state: str,
        accept_states: set[str],
        reject_states: set[str],
        transitions: dict[tuple[str, str], tuple[str, str, str]],
    ) -> None:
        """SingleTapeTM nesnesini başlatır. Doğrudan çağırmak yerine from_yaml kullanın."""
        self.name = name
        self.description = description
        self.states = states
        self.blank = blank
        self.start_state = start_state
        self.accept_states = accept_states
        self.reject_states = reject_states
        self.transitions = transitions

    # ------------------------------------------------------------------
    # YAML'dan yükleme
    # ------------------------------------------------------------------

    @classmethod
    def from_yaml(cls, path: str) -> "SingleTapeTM":
        """
        YAML dosyasından bir SingleTapeTM nesnesi oluşturur.

        Args:
            path: YAML dosyasının yolu (örn. 'machines/binary_increment.yaml')

        Returns:
            Yüklenmiş SingleTapeTM nesnesi

        Raises:
            FileNotFoundError: Dosya bulunamazsa
            ValueError: YAML formatı geçersizse veya zorunlu alan eksikse
        """
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"YAML dosyası bulunamadı: {path}")
        except yaml.YAMLError as e:
            raise ValueError(f"YAML parse hatası ({path}): {e}")

        # Zorunlu alanları kontrol et
        zorunlu_alanlar = [
            "states", "input_alphabet", "tape_alphabet",
            "blank", "start_state", "accept_states", "transitions"
        ]
        for alan in zorunlu_alanlar:
            if alan not in data:
                raise ValueError(
                    f"YAML dosyasında zorunlu alan eksik: '{alan}' — dosya: {path}"
                )

        # Geçiş tablosunu sözlük yapısına dönüştür
        # Anahtar: (mevcut_durum, okunan_sembol)
        # Değer  : (yazılacak_sembol, hareket_yönü, sonraki_durum)
        gecisler: dict[tuple[str, str], tuple[str, str, str]] = {}
        for t in data["transitions"]:
            for gerekli in ["state", "read", "write", "move", "next"]:
                if gerekli not in t:
                    raise ValueError(
                        f"Geçiş kuralında eksik alan: '{gerekli}' — kural: {t}"
                    )
            anahtar = (str(t["state"]), str(t["read"]))
            if anahtar in gecisler:
                raise ValueError(
                    f"Aynı (durum, sembol) için iki geçiş kuralı var: {anahtar}"
                )
            gecisler[anahtar] = (str(t["write"]), str(t["move"]), str(t["next"]))

        return cls(
            name=str(data.get("name", "isimsiz")),
            description=str(data.get("description", "")),
            states=list(data["states"]),
            blank=str(data["blank"]),
            start_state=str(data["start_state"]),
            accept_states=set(str(s) for s in data["accept_states"]),
            reject_states=set(str(s) for s in data.get("reject_states", [])),
            transitions=gecisler,
        )

    # ------------------------------------------------------------------
    # Çalıştırma motoru
    # ------------------------------------------------------------------

    def run(
        self,
        input_string: str,
        max_steps: int = 1000,
        verbose: bool = False,
    ) -> RunResult:
        """
        Turing makinesini verilen girdi üzerinde çalıştırır.

        Args:
            input_string : Başlangıç şeridine yazılacak girdi dizgisi
            max_steps    : İzin verilen maksimum adım sayısı (sonsuz döngü koruması)
            verbose      : True ise her adım terminale yazdırılır

        Returns:
            RunResult nesnesi (accepted, reason, final_tape, steps, history)
        """

        # --- Şeridi hazırla ---
        # Şeridi list[str] olarak tutuyoruz. String immutable olduğu için
        # her yazma işlemi yeni string yaratır — bu hem yavaş hem buggy olur.
        # list kullanınca tape[head] = 'X' gibi yerinde değişiklik yapabiliyoruz.
        if input_string:
            serit: list[str] = list(input_string)
        else:
            serit = [self.blank]  # Boş girdi: en az bir blank hücre

        kafa = 0                        # Kafanın mevcut konumu (0-tabanlı)
        mevcut_durum = self.start_state  # Başlangıç durumu
        tarih: list[Configuration] = [] # Her adımın anlık görüntüsü

        # --- Ana döngü ---
        for adim in range(max_steps + 1):

            # 1. Bu anın görüntüsünü tarih listesine kaydet
            tarih.append(Configuration(
                state=mevcut_durum,
                tape="".join(serit),
                head_position=kafa,
            ))

            # 2. Verbose mod: her adımı ekrana bas
            if verbose:
                self._verbose_yazdir(adim, mevcut_durum, serit, kafa)

            # 3. Kabul durumuna ulaşıldı mı?
            if mevcut_durum in self.accept_states:
                return RunResult(
                    accepted=True,
                    reason="accept",
                    final_tape="".join(serit),
                    steps=adim,
                    history=tarih,
                )

            # 4. Ret durumuna ulaşıldı mı?
            if mevcut_durum in self.reject_states:
                return RunResult(
                    accepted=False,
                    reason="reject",
                    final_tape="".join(serit),
                    steps=adim,
                    history=tarih,
                )

            # 5. Geçiş kuralını bul
            okunan_sembol = serit[kafa]
            anahtar = (mevcut_durum, okunan_sembol)

            if anahtar not in self.transitions:
                # Bu (durum, sembol) çifti için kural yok → makine takılır
                return RunResult(
                    accepted=False,
                    reason="no_transition",
                    final_tape="".join(serit),
                    steps=adim,
                    history=tarih,
                )

            yazilacak, hareket, sonraki_durum = self.transitions[anahtar]

            # 6. Şeride yaz
            serit[kafa] = yazilacak

            # 7. Kafayı hareket ettir
            if hareket == "R":
                kafa += 1
                if kafa >= len(serit):
                    # Şeritin sağına taştı: yeni blank hücre ekle
                    serit.append(self.blank)
            elif hareket == "L":
                if kafa == 0:
                    # Şeritin soluna taştı: başa blank ekle, kafa 0'da kalır
                    # (Alternatif: hata fırlatmak. Biz genişletmeyi tercih ettik.)
                    # README'de bu kararı belirtiyoruz.
                    serit.insert(0, self.blank)
                    # kafa zaten 0, insert sonrası da 0'da kalmasını istiyoruz
                    # ama insert(0,...) tüm indeksleri 1 kaydırır, bu yüzden düzeltme:
                    # kafa 0'da zaten, insert sonrası kafa hâlâ eski pozisyonun sağındaki
                    # hücreyi gösterir. Düzeltme gerekmez — kafa 0'da kalır.
                else:
                    kafa -= 1
            else:
                raise ValueError(f"Geçersiz hareket yönü: '{hareket}' (R veya L olmalı)")

            # 8. Durumu güncelle
            mevcut_durum = sonraki_durum

        # --- Döngüden normal çıkış: max_steps aşıldı ---
        return RunResult(
            accepted=False,
            reason="timeout",
            final_tape="".join(serit),
            steps=max_steps,
            history=tarih,
        )

    # ------------------------------------------------------------------
    # Yardımcı metotlar
    # ------------------------------------------------------------------

    def _verbose_yazdir(
        self,
        adim: int,
        durum: str,
        serit: list[str],
        kafa: int,
    ) -> None:
        """
        Verbose modda tek bir adımın çıktısını ödev şartnamesine uygun formatta basar.

        Çıktı formatı:
            Adım 0 | Durum: q0 | Şerit: [1]011B | Hareket: R

        Args:
            adim  : Adım numarası
            durum : Mevcut durum adı
            serit : Şeridin mevcut içeriği (list)
            kafa  : Kafanın konumu
        """
        # Kafa konumundaki sembolü köşeli parantez içine al
        gorsel_parcalar = []
        for i, sembol in enumerate(serit):
            if i == kafa:
                gorsel_parcalar.append(f"[{sembol}]")
            else:
                gorsel_parcalar.append(sembol)
        gorsel_serit = "".join(gorsel_parcalar)

        print(f"Adım {adim} | Durum: {durum} | Şerit: {gorsel_serit}")

    def __repr__(self) -> str:
        """Nesnenin kısa string temsili."""
        return (
            f"SingleTapeTM(name='{self.name}', "
            f"states={len(self.states)}, "
            f"transitions={len(self.transitions)})"
        )