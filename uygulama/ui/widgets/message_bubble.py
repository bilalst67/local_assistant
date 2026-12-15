"""Kullanıcı, asistan ve sistem mesajı balonu."""

import html

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout

from .formatting import metni_zenginlestir
from .theme import tema_renkleri_getir

class MesajBalonu(QFrame):
    def __init__(self, tur, baslik, ham_metin=""):
        super().__init__()
        self.tur = tur
        self.baslik = baslik
        self.ham_metin = ham_metin

        self.duzen = QVBoxLayout(self)
        self.duzen.setContentsMargins(14, 10, 14, 10)
        self.duzen.setSpacing(4)

        if tur == "log":
            self.lbl_icerik = QLabel(ham_metin)
            self.lbl_icerik.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.lbl_icerik.setWordWrap(True)
            self.duzen.addWidget(self.lbl_icerik)
        else:
            self.lbl_baslik = QLabel(baslik)
            self.duzen.addWidget(self.lbl_baslik)

            self.lbl_icerik = QLabel()
            self.lbl_icerik.setWordWrap(True)
            self.lbl_icerik.setTextFormat(Qt.TextFormat.RichText)
            self.lbl_icerik.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self.lbl_icerik.setOpenExternalLinks(True)
            self.duzen.addWidget(self.lbl_icerik)

        self.temayi_guncelle()

    def icerik_guncelle(self, yeni_ham_metin, bekleme=False):
        self.ham_metin = yeni_ham_metin
        t = tema_renkleri_getir()
        if bekleme:
            self.lbl_icerik.setText('<i style="color:#d97706;">⏳ Yanıt bekleniyor...</i>')
        else:
            self.lbl_icerik.setText(metni_zenginlestir(yeni_ham_metin, t))

    def temayi_guncelle(self):
        t = tema_renkleri_getir()
        if self.tur == "log":
            self.setStyleSheet(
                f"QFrame {{ background-color: {t['sistem_bg']}; border-radius: 10px; border: none; }}"
            )
            self.lbl_icerik.setStyleSheet(
                f"color: {t['sistem_fg']}; font-family: monospace; font-size: 12px; background: transparent;"
            )
        elif self.tur == "user":
            self.setStyleSheet(
                f"QFrame {{ background-color: {t['user_bg']}; border-radius: 14px; border: none; }}"
            )
            self.lbl_baslik.setStyleSheet(
                f"color: {t['user_sub']}; font-size: 11px; font-weight: bold; background: transparent;"
            )
            self.lbl_icerik.setStyleSheet(
                f"color: {t['user_fg']}; font-size: 14px; background: transparent;"
            )
            self.lbl_icerik.setText(html.escape(self.ham_metin).replace('\n', '<br>'))
        elif self.tur == "bot":
            self.setStyleSheet(
                f"QFrame {{ background-color: {t['bot_bg']}; border: 1px solid {t['bot_border']}; border-radius: 14px; }}"
            )
            self.lbl_baslik.setStyleSheet(
                f"color: {t['bot_sub']}; font-size: 11px; font-weight: bold; background: transparent; border: none;"
            )
            self.lbl_icerik.setStyleSheet(
                f"color: {t['bot_fg']}; font-size: 14px; background: transparent; border: none;"
            )
            if self.ham_metin:
                self.lbl_icerik.setText(metni_zenginlestir(self.ham_metin, t))
