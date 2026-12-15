"""OllamaKurulumWorker arka plan işçisi."""

import shutil
import subprocess
from PyQt6.QtCore import QThread, pyqtSignal

class OllamaKurulumWorker(QThread):
    log_sinyal = pyqtSignal(str)
    bitti_sinyal = pyqtSignal(bool)

    def __init__(self, sifre):
        super().__init__()
        self.sifre = sifre

    def run(self):
        self.log_sinyal.emit("Sistem dağıtımı kontrol ediliyor ve Ollama kuruluyor...")
        try:
            if shutil.which("pacman"):
                self.log_sinyal.emit("Arch/CachyOS tespit edildi. Paket deposundan kurulum başlatılıyor...")
                komut = f'echo "{self.sifre}" | sudo -S pacman -S --noconfirm ollama'
                islem = subprocess.run(komut, shell=True, capture_output=True, text=True)
                if islem.returncode == 0:
                    self.log_sinyal.emit("Ollama paket deposundan başarıyla kuruldu!")
                    self.bitti_sinyal.emit(True)
                    return

            self.log_sinyal.emit("Resmi Ollama Linux kurulum betiği çalıştırılıyor...")
            komut = f'echo "{self.sifre}" | sudo -S sh -c "curl -fsSL https://ollama.com/install.sh | sh"'
            islem = subprocess.run(komut, shell=True, capture_output=True, text=True)
            if islem.returncode == 0:
                self.log_sinyal.emit("Ollama kurulumu tamamlandı!")
                self.bitti_sinyal.emit(True)
            else:
                self.log_sinyal.emit(f"Kurulum hatası: {islem.stderr.strip()}")
                self.bitti_sinyal.emit(False)
        except Exception as e:
            self.log_sinyal.emit(f"Beklenmeyen kurulum hatası: {e}")
            self.bitti_sinyal.emit(False)
