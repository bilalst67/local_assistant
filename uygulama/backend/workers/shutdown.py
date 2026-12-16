"""Model ve Ollama servisini kapatma işçisi."""

import subprocess

from PyQt6.QtCore import QThread


class OllamaKapatWorker(QThread):
    def __init__(self, aktif_model, servisi_durdur):
        super().__init__()
        self.aktif_model = aktif_model
        self.servisi_durdur = servisi_durdur
        self.hata = ""

    def run(self):
        komutlar = []
        if self.aktif_model:
            komutlar.append(["ollama", "stop", self.aktif_model])
        if self.servisi_durdur:
            komutlar.append(["pkexec", "systemctl", "stop", "ollama"])

        hatalar = []
        for komut in komutlar:
            try:
                sonuc = subprocess.run(komut, capture_output=True, text=True)
            except OSError as hata:
                hatalar.append(f"{' '.join(komut)} çalıştırılamadı: {hata}")
                continue
            if sonuc.returncode != 0:
                detay = sonuc.stderr.strip() or f"Çıkış kodu: {sonuc.returncode}"
                hatalar.append(f"{' '.join(komut)} başarısız: {detay}")
        self.hata = "\n".join(hatalar)
