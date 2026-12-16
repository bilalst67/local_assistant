"""Ana pencere bileşenlerinin ilk kurulumu."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea, QVBoxLayout, QWidget

from ...config import SISTEM_TALIMATI


class WindowSetupMixin:
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ollama Yerel Asistan")
        self.resize(880, 680)
        self.aktif_model = ""
        self.onceki_aktif_model = ""
        self.gecmis = [SISTEM_TALIMATI]
        self.balonlar = []
        self.aktif_bot_balonu = None
        self.aktif_terminal_karti = None
        self._kapanis_islemi_basladi = False
        self._kapanis_islemi_bitti = False

        merkez = QWidget()
        self.setCentralWidget(merkez)
        ana_duzen = QVBoxLayout(merkez)
        ana_duzen.setContentsMargins(14, 14, 14, 14)
        ana_duzen.setSpacing(10)

        ust_bar = QHBoxLayout()
        model_lbl = QLabel("Aktif Model:")
        model_lbl.setStyleSheet("font-weight: bold;")
        ust_bar.addWidget(model_lbl)

        self.model_combo = QComboBox()
        self.model_combo.setMinimumWidth(200)
        self.model_combo.setStyleSheet("padding: 5px 10px; font-weight: bold;")
        self.model_combo.setEnabled(False)
        self.model_combo.currentTextChanged.connect(self.model_degistir)
        ust_bar.addWidget(self.model_combo)

        self.hizli_sil_btn = QPushButton("Aktif Modeli Sil")
        self.hizli_sil_btn.setStyleSheet("padding: 5px 10px; color: #dc2626;")
        self.hizli_sil_btn.setEnabled(False)
        self.hizli_sil_btn.clicked.connect(self.aktif_modeli_sil)
        ust_bar.addWidget(self.hizli_sil_btn)

        ust_bar.addStretch()

        self.temizle_btn = QPushButton("Sohbeti Temizle")
        self.temizle_btn.setStyleSheet("padding: 6px 12px;")
        self.temizle_btn.clicked.connect(self.sohbeti_temizle)
        ust_bar.addWidget(self.temizle_btn)

        self.kutuphane_btn = QPushButton("+ Model İndir / Yönet")
        self.kutuphane_btn.setStyleSheet("padding: 6px 14px; font-weight: bold;")
        self.kutuphane_btn.setEnabled(False)
        self.kutuphane_btn.clicked.connect(self.kutuphane_ac)
        ust_bar.addWidget(self.kutuphane_btn)

        ana_duzen.addLayout(ust_bar)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.sohbet_konteyner = QWidget()
        self.sohbet_duzen = QVBoxLayout(self.sohbet_konteyner)
        self.sohbet_duzen.setContentsMargins(16, 16, 16, 16)
        self.sohbet_duzen.setSpacing(12)
        self.sohbet_duzen.addStretch()

        self.scroll.setWidget(self.sohbet_konteyner)
        ana_duzen.addWidget(self.scroll)

        alt_bar = QHBoxLayout()
        self.giris = QLineEdit()
        self.giris.setPlaceholderText("Mesajını yaz ve Enter'a bas...")
        self.giris.setStyleSheet("padding: 10px 14px; font-size: 14px; border-radius: 8px;")
        self.giris.setEnabled(False)
        self.giris.returnPressed.connect(self.mesaj_gonder)
        alt_bar.addWidget(self.giris)

        self.gonder_btn = QPushButton("Gönder")
        self.gonder_btn.setStyleSheet(
            "QPushButton { padding: 10px 22px; font-size: 14px; font-weight: bold; "
            "border-radius: 8px; background-color: #2563eb; color: white; }"
            "QPushButton:disabled { background-color: #64748b; color: #cbd5e1; }"
        )
        self.gonder_btn.setEnabled(False)
        self.gonder_btn.clicked.connect(self.mesaj_gonder)
        alt_bar.addWidget(self.gonder_btn)

        ana_duzen.addLayout(alt_bar)

        self.temayi_uygula()
        self.baslangic_kontrolu()
