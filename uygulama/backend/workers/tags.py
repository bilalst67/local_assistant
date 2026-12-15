"""EtiketGetirWorker arka plan işçisi."""

import re
import urllib.request
from PyQt6.QtCore import QThread, pyqtSignal

class EtiketGetirWorker(QThread):
    """Tıklanan modelin Ollama kütüphanesindeki boyut etiketlerini (:3b, :7b vb.) çeker."""
    etiketler_sinyal = pyqtSignal(str, list)

    def __init__(self, model_adi):
        super().__init__()
        self.tam_ad = model_adi
        self.temel_ad = model_adi.split(":")[0]

    def run(self):
        etiketler = []
        if ":" in self.tam_ad:
            etiketler.append(self.tam_ad)

        try:
            url = f"https://ollama.com/library/{self.temel_ad}/tags"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            html_icerik = urllib.request.urlopen(req, timeout=5).read().decode("utf-8", errors="ignore")
            bulunanlar = re.findall(rf'href="/library/{re.escape(self.temel_ad)}:([a-zA-Z0-9._-]+)"', html_icerik)
            for et in bulunanlar:
                aday = f"{self.temel_ad}:{et}"
                if aday not in etiketler:
                    etiketler.append(aday)
        except Exception:
            pass

        if not etiketler:
            etiketler = [self.tam_ad]
        self.etiketler_sinyal.emit(self.tam_ad, etiketler[:15])
