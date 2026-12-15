"""Sohbet balonları, tema ve yanıt biçimlendirme bileşenleri."""

import html
import re

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPalette, QTextCursor
from PyQt6.QtWidgets import QApplication, QFrame, QHBoxLayout, QLabel, QProgressBar, QPushButton, QTextEdit, QVBoxLayout

def sistem_koyu_mu():
    palet = QApplication.palette()
    return palet.color(QPalette.ColorRole.Window).lightness() < 128

def tema_renkleri_getir():
    if sistem_koyu_mu():
        return {
            "alan_bg": "#14161a",
            "alan_border": "#2a2e37",
            "sistem_bg": "#22262e",
            "sistem_fg": "#9ca3af",
            "user_bg": "#2563eb",
            "user_fg": "#ffffff",
            "user_sub": "#bfdbfe",
            "bot_bg": "#1e222a",
            "bot_border": "#303642",
            "bot_fg": "#e5e7eb",
            "bot_sub": "#34d399",
            "kod_bg": "#0f1115",
            "kod_border": "#2d333f",
            "kod_fg": "#e2e8f0",
            "inline_bg": "#2c323d",
            "inline_fg": "#fca5a5",
            "think_bg": "#181b22",
            "think_border": "#6366f1",
            "think_fg": "#9ca3af"
        }
    else:
        return {
            "alan_bg": "#f1f5f9",
            "alan_border": "#cbd5e1",
            "sistem_bg": "#e2e8f0",
            "sistem_fg": "#475569",
            "user_bg": "#2563eb",
            "user_fg": "#ffffff",
            "user_sub": "#dbeafe",
            "bot_bg": "#ffffff",
            "bot_border": "#cbd5e1",
            "bot_fg": "#1e293b",
            "bot_sub": "#059669",
            "kod_bg": "#f8fafc",
            "kod_border": "#cbd5e1",
            "kod_fg": "#0f172a",
            "inline_bg": "#e2e8f0",
            "inline_fg": "#be123c",
            "think_bg": "#f8fafc",
            "think_border": "#6366f1",
            "think_fg": "#64748b"
        }

def metni_zenginlestir(ham_metin, t):
    if "<think>" in ham_metin and "</think>" not in ham_metin:
        ham_metin = ham_metin + "\n</think>"

    metin = html.escape(ham_metin)

    def think_cevir(m):
        icerik = m.group(1).strip()
        if not icerik:
            return ""
        return (
            f'<div style="background-color:{t["think_bg"]}; border-left:3px solid {t["think_border"]}; '
            f'padding:8px 10px; margin-bottom:8px; color:{t["think_fg"]}; font-size:12px; font-style:italic;">'
            f'<div style="font-weight:bold; font-style:normal; color:{t["think_border"]}; margin-bottom:3px;">💭 Düşünce Süreci</div>'
            f'{icerik}</div>'
        )
    metin = re.sub(r'&lt;think&gt;(.*?)&lt;/think&gt;', think_cevir, metin, flags=re.DOTALL)

    def kod_cevir(m):
        dil = (m.group(1) or "KOD").upper()
        kod = m.group(2).strip()
        return (
            f'<div style="background-color:{t["kod_bg"]}; border:1px solid {t["kod_border"]}; '
            f'padding:8px; margin-top:6px; margin-bottom:6px; font-family:monospace;">'
            f'<div style="font-size:11px; color:{t["sistem_fg"]}; margin-bottom:4px;">[{dil}]</div>'
            f'<pre style="margin:0; color:{t["kod_fg"]}; white-space:pre-wrap;">{kod}</pre></div>'
        )
    metin = re.sub(r'```([a-zA-Z0-9_-]*)\n(.*?)```', kod_cevir, metin, flags=re.DOTALL)

    metin = re.sub(r'^###\s+(.+)$', r'<div style="font-size:15px; font-weight:bold; margin-top:8px; margin-bottom:4px;">\1</div>', metin, flags=re.MULTILINE)
    metin = re.sub(r'^##\s+(.+)$', r'<div style="font-size:16px; font-weight:bold; margin-top:10px; margin-bottom:4px;">\1</div>', metin, flags=re.MULTILINE)

    metin = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', metin)
    metin = re.sub(
        r'`([^`]+)`',
        rf'<span style="background-color:{t["inline_bg"]}; color:{t["inline_fg"]}; font-family:monospace; padding:1px 4px;">\1</span>',
        metin
    )

    parcalar = re.split(r'(<pre.*?>.*?</pre>)', metin, flags=re.DOTALL)
    for i in range(0, len(parcalar), 2):
        parcalar[i] = parcalar[i].replace('\n', '<br>')
    return "".join(parcalar)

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

class TerminalBalonu(QFrame):
    """Sohbet ekranında canlı terminal çıktısı, yüzde barı ve sohbet içi Evet/Hayır iptal onayı sunan kart."""
    iptal_onaylandi_sinyal = pyqtSignal()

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

    def onay_alanini_goster(self):
        self.iptal_btn.setEnabled(False)
        self.onay_kutusu.setVisible(True)

    def hayir_tiklandi(self):
        self.onay_kutusu.setVisible(False)
        self.iptal_btn.setEnabled(True)

    def evet_tiklandi(self):
        self.onay_kutusu.setVisible(False)
        self.iptal_btn.setVisible(False)
        self.iptal_onaylandi_sinyal.emit()

    def islem_kapandi_ui(self):
        self.onay_kutusu.setVisible(False)
        self.iptal_btn.setVisible(False)

    def guncelle(self, baslik, renk, yuzde, satir, ayni_satir):
        self.baslik_lbl.setText(baslik)
        self.baslik_lbl.setStyleSheet(f"color: {renk}; font-weight: bold; font-size: 13px; border: none;")
        if yuzde >= 0:
            self.bar.setValue(yuzde)
            self.yuzde_lbl.setText(f"%{yuzde}")

        imlec = self.term.textCursor()
        imlec.movePosition(QTextCursor.MoveOperation.End)
        if ayni_satir:
            imlec.movePosition(QTextCursor.MoveOperation.StartOfBlock, QTextCursor.MoveMode.KeepAnchor)
            imlec.removeSelectedText()
            imlec.insertText(satir)
        else:
            if self.term.toPlainText():
                imlec.insertText("\n" + satir)
            else:
                imlec.insertText(satir)
        self.term.setTextCursor(imlec)
        self.term.ensureCursorVisible()

    def temayi_guncelle(self):
        pass
