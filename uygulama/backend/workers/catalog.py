"""OnlineKatalogWorker arka plan işçisi."""

import re
import urllib.request
from PyQt6.QtCore import QThread, pyqtSignal

from ...config import YEDEK_ACIKLAMALAR
from ...services.ollama_service import yuklu_modelleri_getir

class OnlineKatalogWorker(QThread):
    liste_hazir_sinyal = pyqtSignal(list)

    def run(self):
        yukluler = yuklu_modelleri_getir()
        sonuc = []
        eklenen_adlar = set()

        for ym in yukluler:
            ad = ym["ad"]
            aciklama = YEDEK_ACIKLAMALAR.get(ad, YEDEK_ACIKLAMALAR.get(ad.split(":")[0], "Sistemde kurulu yerel model."))
            sonuc.append({"ad": ad, "boyut": ym["boyut"], "durum": "Yüklü", "aciklama": aciklama})
            eklenen_adlar.add(ad)
            eklenen_adlar.add(ad.split(":")[0])

        for ad, aciklama in YEDEK_ACIKLAMALAR.items():
            if ad not in eklenen_adlar and ad.split(":")[0] not in eklenen_adlar:
                sonuc.append({"ad": ad, "boyut": "Otomatik", "durum": "İndirilebilir", "aciklama": aciklama})
                eklenen_adlar.add(ad)
                eklenen_adlar.add(ad.split(":")[0])

        try:
            req = urllib.request.Request("https://ollama.com/library", headers={"User-Agent": "Mozilla/5.0"})
            html_icerik = urllib.request.urlopen(req, timeout=6).read().decode("utf-8", errors="ignore")
            bloklar = re.findall(r'href="/library/([a-zA-Z0-9._-]+)".*?<p[^>]*>(.*?)</p>', html_icerik, re.DOTALL)
            for ad, ham_aciklama in bloklar:
                temiz_aciklama = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', ham_aciklama)).strip()
                if ad not in eklenen_adlar:
                    sonuc.append({
                        "ad": ad,
                        "boyut": "Otomatik",
                        "durum": "İndirilebilir",
                        "aciklama": temiz_aciklama if temiz_aciklama else "Ollama Resmi Kütüphane Modeli."
                    })
                    eklenen_adlar.add(ad)
        except Exception:
            pass

        self.liste_hazir_sinyal.emit(sonuc)
