"""Ana pencere tema, mesaj balonu ve kaydırma davranışları."""

from PyQt6.QtCore import QEvent, QTimer
from PyQt6.QtWidgets import QHBoxLayout

from ..widgets import MesajBalonu, tema_renkleri_getir


class WindowDisplayMixin:
    def changeEvent(self, event):
        if event.type() in (QEvent.Type.ApplicationPaletteChange, QEvent.Type.PaletteChange):
            self.temayi_uygula()
        super().changeEvent(event)

    def temayi_uygula(self):
        t = tema_renkleri_getir()
        self.scroll.setStyleSheet(
            f"QScrollArea {{ background-color: {t['alan_bg']}; border: 1px solid {t['alan_border']}; border-radius: 10px; }}"
        )
        self.sohbet_konteyner.setStyleSheet(f"background-color: {t['alan_bg']};")
        for balon in self.balonlar:
            balon.temayi_guncelle()

    def en_alta_kaydir(self):
        QTimer.singleShot(20, lambda: self.scroll.verticalScrollBar().setValue(
            self.scroll.verticalScrollBar().maximum()
        ))

    def balon_ekle(self, tur, baslik, metin, bekleme=False):
        balon = MesajBalonu(tur, baslik, metin)
        if bekleme:
            balon.icerik_guncelle("", bekleme=True)

        satir = QHBoxLayout()
        satir.setContentsMargins(0, 0, 0, 0)

        if tur == "log":
            satir.addStretch()
            satir.addWidget(balon)
            satir.addStretch()
        elif tur == "user":
            balon.setMaximumWidth(560)
            satir.addStretch()
            satir.addWidget(balon)
        elif tur == "bot":
            balon.setMaximumWidth(640)
            satir.addWidget(balon)
            satir.addStretch()

        self.sohbet_duzen.insertLayout(self.sohbet_duzen.count() - 1, satir)
        self.balonlar.append(balon)
        self.en_alta_kaydir()
        return balon

    def log_yaz(self, metin):
        self.balon_ekle("log", "", metin)
