"""Sohbet geçmişi ve yanıt akışı davranışları."""

import re

from ...backend.workers import SohbetWorker
from ...config import SISTEM_TALIMATI


class WindowChatMixin:
    def sohbeti_temizle(self):
        self.gecmis = [SISTEM_TALIMATI]
        while self.sohbet_duzen.count() > 1:
            oge = self.sohbet_duzen.takeAt(0)
            if oge.layout():
                while oge.layout().count():
                    alt = oge.layout().takeAt(0)
                    if alt.widget():
                        alt.widget().deleteLater()
        self.balonlar.clear()
        self.log_yaz(f"Sohbet temizlendi • Aktif Model: {self.aktif_model}")

    def mesaj_gonder(self):
        soru = self.giris.text().strip()
        if not soru or not self.giris.isEnabled():
            return

        self.giris.clear()
        self.kilitleri_ac(False)

        self.balon_ekle("user", "Sen", soru)
        self.aktif_bot_balonu = self.balon_ekle("bot", f"AI • {self.aktif_model}", "", bekleme=True)

        self.gecmis.append({'role': 'user', 'content': soru})
        self.sohbet_worker = SohbetWorker(self.aktif_model, self.gecmis)
        self.sohbet_worker.parca_sinyal.connect(self.canli_yanit_guncelle)
        self.sohbet_worker.bitti_sinyal.connect(self.yanit_bitti)
        self.sohbet_worker.hata_sinyal.connect(self.yanit_hatasi)
        self.sohbet_worker.start()

    def canli_yanit_guncelle(self, birikmis_metin):
        if self.aktif_bot_balonu:
            self.aktif_bot_balonu.icerik_guncelle(birikmis_metin, bekleme=False)
            self.en_alta_kaydir()

    def yanit_bitti(self, tam_cevap):
        if self.aktif_bot_balonu:
            self.aktif_bot_balonu.icerik_guncelle(tam_cevap, bekleme=False)
            self.aktif_bot_balonu = None
        temiz_gecmis_metni = re.sub(r'<think>.*?</think>\n?', '', tam_cevap, flags=re.DOTALL).strip()
        self.gecmis.append({'role': 'assistant', 'content': temiz_gecmis_metni})
        self.kilitleri_ac(True)
        self.giris.setFocus()
        self.en_alta_kaydir()

    def yanit_hatasi(self, hata):
        self.log_yaz(f"Bağlantı hatası: {hata}")
        self.kilitleri_ac(True)
