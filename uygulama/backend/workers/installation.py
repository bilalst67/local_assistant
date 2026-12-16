"""OllamaKurulumWorker arka plan işçisi."""

import shutil
import subprocess
from PyQt6.QtCore import QThread, pyqtSignal

class OllamaKurulumWorker(QThread):
    log_sinyal = pyqtSignal(str)
    bitti_sinyal = pyqtSignal(bool)

    def __init__(self):
        super().__init__()

    def run(self):
        if not shutil.which("pkexec"):
            self.log_sinyal.emit(
                "Kurulum için pkexec bulunamadı. Polkit kurulumunu kontrol edin."
            )
            self.bitti_sinyal.emit(False)
            return

        self.log_sinyal.emit("Sistem dağıtımı kontrol ediliyor ve Ollama kuruluyor...")
        try:
            if shutil.which("pacman"):
                self.log_sinyal.emit("Arch/CachyOS tespit edildi. Paket deposundan kurulum başlatılıyor...")
                islem = subprocess.run(
                    ["pkexec", "pacman", "-S", "--noconfirm", "ollama"],
                    capture_output=True, text=True
                )
                if islem.returncode == 0:
                    self.log_sinyal.emit("Ollama paket deposundan başarıyla kuruldu!")
                    self.bitti_sinyal.emit(True)
                    return

            self.log_sinyal.emit("Resmi Ollama Linux kurulum betiği çalıştırılıyor...")
            islem = subprocess.run(
                ["pkexec", "sh", "-c", "curl -fsSL https://ollama.com/install.sh | sh"],
                capture_output=True, text=True
            )
            if islem.returncode == 0:
                self.log_sinyal.emit("Ollama kurulumu tamamlandı!")
                self.bitti_sinyal.emit(True)
            else:
                self.log_sinyal.emit(f"Kurulum hatası: {islem.stderr.strip()}")
                self.bitti_sinyal.emit(False)
        except OSError as hata:
            self.log_sinyal.emit(f"Kurulum komutu çalıştırılamadı: {hata}")
            self.bitti_sinyal.emit(False)
