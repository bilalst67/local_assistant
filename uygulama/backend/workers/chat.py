"""SohbetWorker arka plan işçisi."""

import ollama
from PyQt6.QtCore import QThread, pyqtSignal

class SohbetWorker(QThread):
    parca_sinyal = pyqtSignal(str)
    bitti_sinyal = pyqtSignal(str)
    hata_sinyal = pyqtSignal(str)

    def __init__(self, model, gecmis):
        super().__init__()
        self.model = model
        self.gecmis = gecmis

    def run(self):
        tam_cevap = ""
        dusunce_metni = ""
        try:
            stream = ollama.chat(model=self.model, messages=self.gecmis, stream=True)

            for parca in stream:
                msg = parca.get('message', {})
                kelime = msg.get('content', '')
                dusunce = msg.get('thinking', '')

                if dusunce:
                    dusunce_metni += dusunce
                if kelime:
                    tam_cevap += kelime

                if dusunce_metni:
                    ekran_metni = f"<think>{dusunce_metni}</think>\n{tam_cevap}"
                else:
                    ekran_metni = tam_cevap

                if ekran_metni.strip():
                    self.parca_sinyal.emit(ekran_metni)

            if dusunce_metni:
                son_ekran = f"<think>{dusunce_metni}</think>\n{tam_cevap}"
            else:
                son_ekran = tam_cevap

            self.bitti_sinyal.emit(son_ekran if son_ekran.strip() else "(Model boş yanıt döndürdü)")
        except Exception as e:
            self.hata_sinyal.emit(str(e))
