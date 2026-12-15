"""İndirme terminal kartının görsel kurulumu."""

from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QProgressBar, QPushButton, QTextEdit, QVBoxLayout

class TerminalSetupMixin:
    def __init__(self, model_adi):
        super().__init__()
        self.setStyleSheet(
            "QFrame { background-color: #0d1117; border: 1px solid #30363d; border-radius: 12px; }"
        )
        duzen = QVBoxLayout(self)
        duzen.setContentsMargins(14, 12, 14, 12)
        duzen.setSpacing(8)

        ust = QHBoxLayout()
        self.baslik_lbl = QLabel(f"⬇ Hazırlanıyor: {model_adi}")
        self.baslik_lbl.setStyleSheet("color: #58a6ff; font-weight: bold; font-size: 13px; border: none;")
        ust.addWidget(self.baslik_lbl)

        ust.addStretch()

        self.yuzde_lbl = QLabel("%0")
        self.yuzde_lbl.setStyleSheet("color: #3fb950; font-family: monospace; font-weight: bold; font-size: 13px; border: none; margin-right: 8px;")
        ust.addWidget(self.yuzde_lbl)

        self.iptal_btn = QPushButton("✕ İptal Et")
        self.iptal_btn.setStyleSheet(
            "QPushButton { background-color: #da3633; color: white; font-size: 11px; font-weight: bold; "
            "padding: 4px 10px; border-radius: 6px; border: none; }"
            "QPushButton:hover { background-color: #f85149; }"
        )
        self.iptal_btn.clicked.connect(self.onay_alanini_goster)
        ust.addWidget(self.iptal_btn)
        duzen.addLayout(ust)

        self.onay_kutusu = QFrame()
        self.onay_kutusu.setVisible(False)
        self.onay_kutusu.setStyleSheet(
            "QFrame { background-color: #161b22; border: 1px solid #f85149; border-radius: 8px; }"
        )
        onay_duzen = QHBoxLayout(self.onay_kutusu)
        onay_duzen.setContentsMargins(10, 8, 10, 8)

        onay_metin = QLabel("İndirme iptal edilsin ve yarım kalan dosyalar silinsin mi?")
        onay_metin.setStyleSheet("color: #ffa657; font-size: 12px; font-weight: bold; border: none;")
        onay_metin.setWordWrap(True)
        onay_duzen.addWidget(onay_metin, 1)

        self.evet_btn = QPushButton("Evet")
        self.evet_btn.setStyleSheet(
            "background-color: #da3633; color: white; font-weight: bold; padding: 4px 12px; border-radius: 5px; border: none;"
        )
        self.evet_btn.clicked.connect(self.evet_tiklandi)
        onay_duzen.addWidget(self.evet_btn)

        self.hayir_btn = QPushButton("Hayır")
        self.hayir_btn.setStyleSheet(
            "background-color: #303642; color: #e5e7eb; font-weight: bold; padding: 4px 12px; border-radius: 5px; border: none;"
        )
        self.hayir_btn.clicked.connect(self.hayir_tiklandi)
        onay_duzen.addWidget(self.hayir_btn)
        duzen.addWidget(self.onay_kutusu)

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(0)
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(8)
        self.bar.setStyleSheet(
            "QProgressBar { background-color: #21262d; border-radius: 4px; border: none; }"
            "QProgressBar::chunk { background-color: #238636; border-radius: 4px; }"
        )
        duzen.addWidget(self.bar)

        self.term = QTextEdit()
        self.term.setReadOnly(True)
        self.term.setFixedHeight(145)
        self.term.setStyleSheet(
            "background-color: #010409; color: #c9d1d9; font-family: monospace; "
            "font-size: 12px; border: 1px solid #21262d; border-radius: 6px; padding: 6px;"
        )
        duzen.addWidget(self.term)
