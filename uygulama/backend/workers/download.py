import os
import subprocess
import time

from PyQt6.QtCore import QThread, pyqtSignal

from .download_cleanup import DownloadCleanupMixin
from .download_output import consume_pull_output


class IndirmeWorker(DownloadCleanupMixin, QThread):
    ilerleme_sinyal = pyqtSignal(str, str, int, str, bool)
    bitti_sinyal = pyqtSignal(str, bool, bool)

    def __init__(self, hedef_model, aktif_model, sifre):
        super().__init__()
        self.hedef_model = hedef_model
        self.aktif_model = aktif_model
        self.sifre = sifre
        self.iptal_edildi = False
        self.alt_islem = None

    def iptal_et(self):
        self.iptal_edildi = True
        if self.alt_islem and self.alt_islem.poll() is None:
            try:
                self.alt_islem.terminate()
                self.alt_islem.wait(timeout=3)
            except Exception:
                try:
                    self.alt_islem.kill()
                except Exception:
                    pass

    def run(self):
        if self.aktif_model:
            self.ilerleme_sinyal.emit(
                f"⏳ Aktif model kapatılıyor: {self.aktif_model}", "#d29922", 0,
                f"$ ollama stop {self.aktif_model} (RAM boşaltılıyor...)", False
            )
            subprocess.run(["ollama", "stop", self.aktif_model], capture_output=True)
            time.sleep(0.6)

        if self.iptal_edildi:
            self._iptal_temizligi_yap()
            return

        self.ilerleme_sinyal.emit(
            f"⬇ İndiriliyor: {self.hedef_model}", "#58a6ff", 0,
            f"$ ollama pull {self.hedef_model}", False
        )
        ortam = os.environ.copy()
        ortam["NO_COLOR"] = "1"

        try:
            self.alt_islem = subprocess.Popen(
                ["ollama", "pull", self.hedef_model],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                env=ortam,
                bufsize=0,
            )
            consume_pull_output(
                self.alt_islem.stdout,
                self.hedef_model,
                self.ilerleme_sinyal.emit,
                lambda: self.iptal_edildi,
            )
            if self.iptal_edildi:
                self.iptal_et()
                self._iptal_temizligi_yap()
                return

            donus_kodu = self.alt_islem.wait()
            if self.iptal_edildi:
                self._iptal_temizligi_yap()
                return

            if donus_kodu == 0:
                self.ilerleme_sinyal.emit(
                    f"✓ Tamamlandı: {self.hedef_model}", "#3fb950", 100,
                    "success • İndirme başarıyla tamamlandı!", False
                )
                self.bitti_sinyal.emit(self.hedef_model, True, False)
            else:
                self.ilerleme_sinyal.emit(
                    f"✕ İndirme Hatası: {self.hedef_model}", "#f85149", 0,
                    f"HATA: İşlem kod {donus_kodu} ile sonlandı.", False
                )
                self.bitti_sinyal.emit(self.hedef_model, False, False)
        except Exception as e:
            if self.iptal_edildi:
                self._iptal_temizligi_yap()
            else:
                self.ilerleme_sinyal.emit(
                    f"✕ İndirme Hatası: {self.hedef_model}", "#f85149", 0,
                    f"HATA: {e}", False
                )
                self.bitti_sinyal.emit(self.hedef_model, False, False)
