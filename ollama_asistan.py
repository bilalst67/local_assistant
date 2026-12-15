#!/usr/bin/env python3
import sys
import os
import re
import glob
import html
import shutil
import subprocess
import time
import urllib.request
import ollama
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QScrollArea, QFrame, QTextEdit, QLineEdit, QPushButton, QComboBox,
    QLabel, QDialog, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QInputDialog, QProgressBar
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QEvent, QTimer
from PyQt6.QtGui import QPalette, QTextCursor

# --- AYARLAR ---
SIFRE = ""

SISTEM_TALIMATI = {
    'role': 'system',
    'content': 'Her zaman akıcı ve net Türkçe konuşan bir asistansın. Kullanıcı İngilizce yazmadıkça asla İngilizce cevap verme.'
}

YEDEK_ACIKLAMALAR = {
    "qwen3.5:4b": "Türkçe dil hakimiyeti ve Linux terminal komutlarında çok başarılı, 16 GB RAM için dengeli model (~3.0 GB).",
    "qwen3:8b": "Yüksek mantık yürütme kapasitesi, detaylı teknik analiz ve akıcı Türkçe desteği (~5.2 GB).",
    "gemma3:4b": "Google tarafından geliştirilen hafif model; doğal ve akıcı Türkçe günlük sohbet için ideal (~3.4 GB).",
    "gemma4:e4b": "Yeni nesil Gemma mimarisi; güçlü muhakeme ve kodlama yeteneği (~4.5 GB).",
    "llama3.2:3b": "Çok düşük RAM ve CPU tüketimiyle yüksek hızda yanıt üreten hafif model (~2.0 GB).",
    "phi4-mini:3.8b": "Microsoft'un kodlama, matematik ve mantık odaklı kompakt modeli (~2.5 GB).",
    "mistral:7b": "Genel amaçlı görevlerde kararlı sonuçlar veren klasik 7B model (~4.1 GB).",
    "deepseek-r1:7b": "Adım adım düşünme (reasoning) yeteneğine sahip problem çözme modeli (~4.7 GB)."
}

# --- SİSTEM TEMASI ALGILAMA ---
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

def yuklu_modelleri_getir():
    try:
        liste = ollama.list()
        modeller = []
        for m in liste.models:
            boyut_gb = f"{m.size / (1024**3):.1f} GB" if getattr(m, 'size', 0) else "-"
            modeller.append({"ad": m.model, "boyut": boyut_gb})
        return modeller if modeller else [{"ad": "qwen3.5:4b", "boyut": "-"}]
    except Exception:
        return [{"ad": "qwen3.5:4b", "boyut": "-"}]

def yarim_kalan_dosyalari_temizle(model_adi, sifre=""):
    """Yarım kalmış Ollama indirme (-partial) dosyalarını diskten temizler."""
    temizlenen = 0
    olasi_dizinler = [
        "/var/lib/ollama/models/blobs",
        "/usr/share/ollama/.ollama/models/blobs",
        os.path.expanduser("~/.ollama/models/blobs")
    ]
    for dizin in olasi_dizinler:
        if os.path.isdir(dizin):
            for dosya in glob.glob(os.path.join(dizin, "*-partial*")):
                try:
                    os.remove(dosya)
                    temizlenen += 1
                except PermissionError:
                    if sifre:
                        subprocess.run(
                            f'echo "{sifre}" | sudo -S rm -f "{dosya}"',
                            shell=True, capture_output=True
                        )
                        temizlenen += 1
                except Exception:
                    pass
    subprocess.run(["ollama", "rm", model_adi], capture_output=True)
    return temizlenen

# --- METİN BİÇİMLENDİRİCİ ---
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

# --- SOHBET EKRANI BİLEŞENLERİ ---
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

# --- ARKA PLAN İŞÇİLERİ ---
class OllamaKurulumWorker(QThread):
    log_sinyal = pyqtSignal(str)
    bitti_sinyal = pyqtSignal(bool)

    def __init__(self, sifre):
        super().__init__()
        self.sifre = sifre

    def run(self):
        self.log_sinyal.emit("Sistem dağıtımı kontrol ediliyor ve Ollama kuruluyor...")
        try:
            if shutil.which("pacman"):
                self.log_sinyal.emit("Arch/CachyOS tespit edildi. Paket deposundan kurulum başlatılıyor...")
                komut = f'echo "{self.sifre}" | sudo -S pacman -S --noconfirm ollama'
                islem = subprocess.run(komut, shell=True, capture_output=True, text=True)
                if islem.returncode == 0:
                    self.log_sinyal.emit("Ollama paket deposundan başarıyla kuruldu!")
                    self.bitti_sinyal.emit(True)
                    return

            self.log_sinyal.emit("Resmi Ollama Linux kurulum betiği çalıştırılıyor...")
            komut = f'echo "{self.sifre}" | sudo -S sh -c "curl -fsSL https://ollama.com/install.sh | sh"'
            islem = subprocess.run(komut, shell=True, capture_output=True, text=True)
            if islem.returncode == 0:
                self.log_sinyal.emit("Ollama kurulumu tamamlandı!")
                self.bitti_sinyal.emit(True)
            else:
                self.log_sinyal.emit(f"Kurulum hatası: {islem.stderr.strip()}")
                self.bitti_sinyal.emit(False)
        except Exception as e:
            self.log_sinyal.emit(f"Beklenmeyen kurulum hatası: {e}")
            self.bitti_sinyal.emit(False)

class BaslatWorker(QThread):
    log_sinyal = pyqtSignal(str)
    hazir_sinyal = pyqtSignal(list)

    def __init__(self, sifre):
        super().__init__()
        self.sifre = sifre

    def run(self):
        self.log_sinyal.emit("Ollama servisi başlatılıyor...")
        komut = f'echo "{self.sifre}" | sudo -S systemctl start ollama'
        islem = subprocess.run(komut, shell=True, capture_output=True, text=True)
        if islem.returncode != 0:
            self.log_sinyal.emit(f"Servis başlatma hatası: {islem.stderr.strip()}")
            return

        self.log_sinyal.emit("API bağlantısı bekleniyor (127.0.0.1:11434)...")
        while True:
            try:
                urllib.request.urlopen("http://127.0.0.1:11434", timeout=1)
                break
            except Exception:
                time.sleep(0.5)

        modeller = [m["ad"] for m in yuklu_modelleri_getir()]
        ilk_model = modeller[0]
        self.log_sinyal.emit(f"{ilk_model} belleğe yükleniyor...")
        try:
            ollama.generate(model=ilk_model, prompt="", keep_alive="5m")
        except Exception:
            pass
        self.hazir_sinyal.emit(modeller)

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

class ModelGecisWorker(QThread):
    log_sinyal = pyqtSignal(str)
    bitti_sinyal = pyqtSignal(str)

    def __init__(self, eski_model, yeni_model):
        super().__init__()
        self.eski_model = eski_model
        self.yeni_model = yeni_model

    def run(self):
        if self.eski_model:
            self.log_sinyal.emit(f"{self.eski_model} kapatılıyor ve RAM'den boşaltılıyor...")
            subprocess.run(["ollama", "stop", self.eski_model], capture_output=True)
        self.log_sinyal.emit(f"{self.yeni_model} belleğe yükleniyor...")
        ollama.generate(model=self.yeni_model, prompt="", keep_alive="5m")
        self.bitti_sinyal.emit(self.yeni_model)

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

class IndirmeWorker(QThread):
    ilerleme_sinyal = pyqtSignal(str, str, int, str, bool)
    bitti_sinyal = pyqtSignal(str, bool, bool)

    def __init__(self, hedef_model, aktif_model, sifre):
        super().__init__()
        self.hedef_model = hedef_model
        self.aktif_model = aktif_model
        self.sifre = sifre
        self.iptal_edildi = False
        self.alt_islem = None

    def iptal_et(self):
        self.iptal_edildi = True
        if self.alt_islem and self.alt_islem.poll() is None:
            try:
                self.alt_islem.terminate()
                self.alt_islem.wait(timeout=3)
            except Exception:
                try:
                    self.alt_islem.kill()
                except Exception:
                    pass

    def run(self):
        if self.aktif_model:
            self.ilerleme_sinyal.emit(
                f"⏳ Aktif model kapatılıyor: {self.aktif_model}", "#d29922", 0,
                f"$ ollama stop {self.aktif_model} (RAM boşaltılıyor...)", False
            )
            subprocess.run(["ollama", "stop", self.aktif_model], capture_output=True)
            time.sleep(0.6)

        if self.iptal_edildi:
            self._iptal_temizligi_yap()
            return

        self.ilerleme_sinyal.emit(
            f"⬇ İndiriliyor: {self.hedef_model}", "#58a6ff", 0,
            f"$ ollama pull {self.hedef_model}", False
        )

        ortam = os.environ.copy()
        ortam["NO_COLOR"] = "1"

        try:
            self.alt_islem = subprocess.Popen(
                ["ollama", "pull", self.hedef_model],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                env=ortam,
                bufsize=0
            )

            tampon = b""
            son_yuzde_satiri_mi = False
            son_durum_satiri = ""

            while True:
                if self.iptal_edildi:
                    self.iptal_et()
                    self._iptal_temizligi_yap()
                    return

                bayt = self.alt_islem.stdout.read(1)
                if not bayt:
                    break

                if bayt in (b"\r", b"\n"):
                    satir = tampon.decode("utf-8", errors="ignore").strip()
                    tampon = b""
                    if not satir:
                        continue

                    satir = re.sub(r'\x1b\[[?0-9;]*[a-zA-Z]', '', satir).strip()
                    satir = re.sub(r'[⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏]', '', satir).strip()
                    if not satir:
                        continue

                    yuzde_eslesme = re.search(r'(\d{1,3})%', satir)
                    if yuzde_eslesme:
                        yuzde = min(100, int(yuzde_eslesme.group(1)))
                        self.ilerleme_sinyal.emit(
                            f"⬇ İndiriliyor: {self.hedef_model}", "#58a6ff",
                            yuzde, satir, son_yuzde_satiri_mi
                        )
                        son_yuzde_satiri_mi = True
                        son_durum_satiri = ""
                    else:
                        ayni_durum = (satir == son_durum_satiri)
                        son_durum_satiri = satir
                        self.ilerleme_sinyal.emit(
                            f"⬇ İndiriliyor: {self.hedef_model}", "#58a6ff",
                            -1, satir, ayni_durum
                        )
                        son_yuzde_satiri_mi = False
                else:
                    tampon += bayt

            donus_kodu = self.alt_islem.wait()
            if self.iptal_edildi:
                self._iptal_temizligi_yap()
                return

            if donus_kodu == 0:
                self.ilerleme_sinyal.emit(
                    f"✓ Tamamlandı: {self.hedef_model}", "#3fb950", 100,
                    "success • İndirme başarıyla tamamlandı!", False
                )
                self.bitti_sinyal.emit(self.hedef_model, True, False)
            else:
                self.ilerleme_sinyal.emit(
                    f"✕ İndirme Hatası: {self.hedef_model}", "#f85149", 0,
                    f"HATA: İşlem kod {donus_kodu} ile sonlandı.", False
                )
                self.bitti_sinyal.emit(self.hedef_model, False, False)

        except Exception as e:
            if self.iptal_edildi:
                self._iptal_temizligi_yap()
            else:
                self.ilerleme_sinyal.emit(
                    f"✕ İndirme Hatası: {self.hedef_model}", "#f85149", 0,
                    f"HATA: {e}", False
                )
                self.bitti_sinyal.emit(self.hedef_model, False, False)

    def _iptal_temizligi_yap(self):
        self.ilerleme_sinyal.emit(
            f"⚠ İptal Edildi: {self.hedef_model}", "#d29922", 0,
            "İndirme kullanıcı tarafından durduruldu. Yarım kalan dosyalar temizleniyor...", False
        )
        silinen = yarim_kalan_dosyalari_temizle(self.hedef_model, self.sifre)
        self.ilerleme_sinyal.emit(
            f"✕ İptal Edildi ve Temizlendi: {self.hedef_model}", "#f85149", 0,
            f"Temizlik tamamlandı ({silinen} geçici parça silindi).", False
        )
        self.bitti_sinyal.emit(self.hedef_model, False, True)

# --- MODEL YÖNETİMİ DİYALOĞU ---
class KutuphaneDialog(QDialog):
    def __init__(self, parent, aktif_model, menu_guncelle_cb):
        super().__init__(parent)
        self.aktif_model = aktif_model
        self.menu_guncelle_cb = menu_guncelle_cb
        self.tum_modeller = []
        self.secili_model_verisi = None
        self.indirilecek_hedef = None

        self.setWindowTitle("Model Yönetimi (İndir / Sil)")
        self.resize(720, 600)

        duzen = QVBoxLayout(self)
        duzen.setSpacing(10)

        self.arama_input = QLineEdit()
        self.arama_input.setPlaceholderText("Model ara veya özel etiket yaz (örn: qwen2.5-coder:3b, qwen3:1.7b)...")
        self.arama_input.setStyleSheet("padding: 8px; font-size: 13px;")
        self.arama_input.textChanged.connect(self.tabloyu_filtrele)
        duzen.addWidget(self.arama_input)

        self.durum_lbl = QLabel("Modeller yükleniyor, lütfen bekleyin...")
        self.durum_lbl.setStyleSheet("font-weight: bold;")
        duzen.addWidget(self.durum_lbl)

        self.tablo = QTableWidget(0, 3)
        self.tablo.setHorizontalHeaderLabels(["Model Adı", "Boyut", "Durum"])
        self.tablo.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tablo.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tablo.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tablo.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tablo.itemSelectionChanged.connect(self.satir_secildi)
        duzen.addWidget(self.tablo)

        detay_baslik = QLabel("Seçili Model Açıklaması:")
        detay_baslik.setStyleSheet("font-weight: bold; margin-top: 2px;")
        duzen.addWidget(detay_baslik)

        self.aciklama_kutusu = QTextEdit()
        self.aciklama_kutusu.setReadOnly(True)
        self.aciklama_kutusu.setMaximumHeight(85)
        self.aciklama_kutusu.setPlaceholderText("Açıklamasını tam okumak ve indirmek/silmek için yukarıdaki listeden bir modele tıklayın...")
        self.aciklama_kutusu.setStyleSheet("font-size: 13px; padding: 6px;")
        duzen.addWidget(self.aciklama_kutusu)

        # --- SÜRÜM / BOYUT ETİKETİ SEÇİCİ ---
        etiket_bar = QHBoxLayout()
        etiket_lbl = QLabel("Sürüm / Boyut Seç:")
        etiket_lbl.setStyleSheet("font-weight: bold;")
        etiket_bar.addWidget(etiket_lbl)

        self.etiket_combo = QComboBox()
        self.etiket_combo.setMinimumWidth(260)
        self.etiket_combo.setStyleSheet("padding: 6px 10px; font-weight: bold;")
        self.etiket_combo.setEnabled(False)
        self.etiket_combo.currentTextChanged.connect(self.etiket_degisti)
        etiket_bar.addWidget(self.etiket_combo)
        etiket_bar.addStretch()
        duzen.addLayout(etiket_bar)

        btn_duzen = QHBoxLayout()
        self.indir_btn = QPushButton("Seçili Modeli İndir")
        self.indir_btn.setStyleSheet("padding: 8px 16px; font-weight: bold;")
        self.indir_btn.setEnabled(False)
        self.indir_btn.clicked.connect(self.indirmeyi_sec_ve_kapat)
        btn_duzen.addWidget(self.indir_btn)

        btn_duzen.addStretch()

        self.sil_btn = QPushButton("Seçili Modeli Sil")
        self.sil_btn.setStyleSheet("padding: 8px 16px; background-color: #dc2626; color: white; font-weight: bold;")
        self.sil_btn.setEnabled(False)
        self.sil_btn.clicked.connect(self.model_sil)
        btn_duzen.addWidget(self.sil_btn)

        duzen.addLayout(btn_duzen)
        self.listeyi_yenile()

    def listeyi_yenile(self):
        self.katalog_worker = OnlineKatalogWorker()
        self.katalog_worker.liste_hazir_sinyal.connect(self.liste_geldi)
        self.katalog_worker.start()

    def liste_geldi(self, liste):
        yukluler = [m for m in liste if m["durum"] == "Yüklü"]
        digerleri = [m for m in liste if m["durum"] != "Yüklü"]
        self.tum_modeller = yukluler + digerleri

        self.durum_lbl.setText(f"{len(yukluler)} yüklü model en üstte listelendi (Toplam {len(self.tum_modeller)} model).")
        self.tabloyu_filtrele()

    def tabloyu_filtrele(self):
        filtre = self.arama_input.text().strip().lower()
        self.tablo.setRowCount(0)
        self.secili_model_verisi = None
        self.aciklama_kutusu.clear()
        self.etiket_combo.clear()
        self.etiket_combo.setEnabled(False)
        self.indir_btn.setEnabled(False)
        self.sil_btn.setEnabled(False)

        for m in self.tum_modeller:
            if filtre in m["ad"].lower() or filtre in m["aciklama"].lower():
                satir = self.tablo.rowCount()
                self.tablo.insertRow(satir)
                self.tablo.setItem(satir, 0, QTableWidgetItem(m["ad"]))
                self.tablo.setItem(satir, 1, QTableWidgetItem(m["boyut"]))
                self.tablo.setItem(satir, 2, QTableWidgetItem(m["durum"]))
                self.tablo.item(satir, 0).setData(Qt.ItemDataRole.UserRole, m)

        if filtre and self.tablo.rowCount() == 0:
            self.aciklama_kutusu.setPlainText(f"'{self.arama_input.text().strip()}' özel model etiketi olarak doğrudan Ollama sunucusundan indirilebilir.")
            self.indir_btn.setText(f"'{self.arama_input.text().strip()}' İndir")
            self.indir_btn.setEnabled(True)
        else:
            self.indir_btn.setText("Seçili Modeli İndir")

    def satir_secildi(self):
        secili = self.tablo.selectedItems()
        if not secili:
            return
        veri = secili[0].data(Qt.ItemDataRole.UserRole)
        self.secili_model_verisi = veri

        self.aciklama_kutusu.setHtml(
            f"<b>Model:</b> {veri['ad']} &nbsp;|&nbsp; <b>Boyut:</b> {veri['boyut']} &nbsp;|&nbsp; <b>Durum:</b> {veri['durum']}<br><br>"
            f"{veri['aciklama']}"
        )

        self.etiket_combo.blockSignals(True)
        self.etiket_combo.clear()
        self.etiket_combo.addItem(veri["ad"])
        self.etiket_combo.setEnabled(False)
        self.etiket_combo.blockSignals(False)

        if veri["durum"] == "Yüklü":
            self.indir_btn.setText("Zaten Yüklü (Güncelle)")
            self.indir_btn.setEnabled(True)
            self.sil_btn.setEnabled(True)
            self.sil_btn.setText(f"{veri['ad']} Sil")
        else:
            self.indir_btn.setText(f"{veri['ad']} İndir")
            self.indir_btn.setEnabled(True)
            self.sil_btn.setEnabled(False)
            self.sil_btn.setText("Seçili Modeli Sil")

        # Arka planda bu modelin :3b, :7b gibi diğer boyutlarını çek
        self.etiket_worker = EtiketGetirWorker(veri["ad"])
        self.etiket_worker.etiketler_sinyal.connect(self.etiketler_geldi)
        self.etiket_worker.start()

    def etiketler_geldi(self, kaynak_ad, etiketler):
        if not self.secili_model_verisi or self.secili_model_verisi["ad"] != kaynak_ad:
            return
        self.etiket_combo.blockSignals(True)
        self.etiket_combo.clear()
        self.etiket_combo.addItems(etiketler)
        self.etiket_combo.setEnabled(True)
        self.etiket_combo.blockSignals(False)
        self.etiket_degisti(self.etiket_combo.currentText())

    def etiket_degisti(self, secilen_etiket):
        if not secilen_etiket:
            return
        yuklu_mu = any(m["ad"] == secilen_etiket and m["durum"] == "Yüklü" for m in self.tum_modeller)
        if yuklu_mu:
            self.indir_btn.setText(f"{secilen_etiket} Güncelle")
        else:
            self.indir_btn.setText(f"{secilen_etiket} İndir")

    def indirmeyi_sec_ve_kapat(self):
        if self.secili_model_verisi and self.etiket_combo.currentText():
            hedef = self.etiket_combo.currentText()
        elif self.secili_model_verisi:
            hedef = self.secili_model_verisi["ad"]
        else:
            hedef = self.arama_input.text().strip()

        if not hedef:
            return
        self.indirilecek_hedef = hedef
        self.accept()

    def model_sil(self):
        if not self.secili_model_verisi:
            return
        hedef = self.secili_model_verisi["ad"]
        if hedef == self.aktif_model:
            QMessageBox.warning(self, "Uyarı", "Şu an aktif olan modeli silemezsin! Önce ana ekrandan başka bir modele geç.")
            return

        onay = QMessageBox.question(
            self, "Model Silme Onayı",
            f"'{hedef}' modelini sistemden kalıcı olarak silmek istediğine emin misin?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if onay != QMessageBox.StandardButton.Yes:
            return

        subprocess.run(["ollama", "rm", hedef], capture_output=True)
        self.durum_lbl.setText(f"{hedef} sistemden silindi.")
        self.durum_lbl.setStyleSheet("color: #d97706; font-weight: bold;")
        self.listeyi_yenile()
        self.menu_guncelle_cb()

# --- ANA PENCERE ---
class AnaPencere(QMainWindow):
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
        self.kullanici_sifresi = SIFRE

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

    def baslangic_kontrolu(self):
        if not self.kullanici_sifresi:
            sifre, ok = QInputDialog.getText(
                self, "Yönetici Parolası",
                "Ollama servisini yönetmek için sistem parolanızı girin:",
                QLineEdit.EchoMode.Password
            )
            if ok and sifre:
                self.kullanici_sifresi = sifre
            else:
                self.log_yaz("Parola girilmediği için servis başlatılamadı.")
                return

        if not shutil.which("ollama"):
            cevap = QMessageBox.question(
                self, "Ollama Bulunamadı",
                "Sisteminizde Ollama kurulu değil. Şimdi otomatik olarak indirip kurmamı ister misiniz?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if cevap == QMessageBox.StandardButton.Yes:
                self.kurulum_worker = OllamaKurulumWorker(self.kullanici_sifresi)
                self.kurulum_worker.log_sinyal.connect(self.log_yaz)
                self.kurulum_worker.bitti_sinyal.connect(self.kurulum_sonucu)
                self.kurulum_worker.start()
            else:
                self.log_yaz("Kurulum iptal edildi.")
        else:
            self.servisi_baslat()

    def kurulum_sonucu(self, basarili):
        if basarili:
            self.servisi_baslat()
        else:
            self.log_yaz("Ollama kurulumu tamamlanamadı.")

    def servisi_baslat(self):
        self.baslat_worker = BaslatWorker(self.kullanici_sifresi)
        self.baslat_worker.log_sinyal.connect(self.log_yaz)
        self.baslat_worker.hazir_sinyal.connect(self.sistem_hazir)
        self.baslat_worker.start()

    def sistem_hazir(self, modeller):
        self.menuyu_guncelle(modeller)
        tema_adi = "Koyu Tema" if sistem_koyu_mu() else "Açık Tema"
        self.log_yaz(f"Hazır • Aktif Model: {self.aktif_model} • Sistem Teması: {tema_adi}")
        self.kilitleri_ac(True)
        self.giris.setFocus()

    def menuyu_guncelle(self, modeller=None):
        if modeller is None:
            modeller = [m["ad"] for m in yuklu_modelleri_getir()]
        self.model_combo.blockSignals(True)
        onceki = self.aktif_model
        self.model_combo.clear()
        self.model_combo.addItems(modeller)
        if onceki in modeller:
            self.model_combo.setCurrentText(onceki)
        else:
            self.aktif_model = modeller[0]
            self.model_combo.setCurrentText(self.aktif_model)
        self.model_combo.blockSignals(False)
        self.hizli_sil_btn.setEnabled(len(modeller) > 1)

    def kilitleri_ac(self, durum):
        self.giris.setEnabled(durum)
        self.gonder_btn.setEnabled(durum)
        self.model_combo.setEnabled(durum)
        self.kutuphane_btn.setEnabled(durum)
        self.hizli_sil_btn.setEnabled(durum and self.model_combo.count() > 1)

    def aktif_modeli_sil(self):
        silinecek = self.aktif_model
        if self.model_combo.count() <= 1:
            QMessageBox.warning(self, "Uyarı", "Sistemde kalan tek modeli silemezsin. Önce yeni bir model indir.")
            return

        onay = QMessageBox.question(
            self, "Aktif Modeli Sil",
            f"'{silinecek}' modelini RAM'den boşaltıp diskten kalıcı olarak silmek istiyor musun?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if onay != QMessageBox.StandardButton.Yes:
            return

        self.kilitleri_ac(False)
        self.log_yaz(f"{silinecek} durduruluyor ve diskten siliniyor...")
        QApplication.processEvents()

        subprocess.run(["ollama", "stop", silinecek], capture_output=True)
        subprocess.run(["ollama", "rm", silinecek], capture_output=True)

        self.aktif_model = ""
        self.menuyu_guncelle()
        self.gecmis = [SISTEM_TALIMATI]

        self.gecis_worker = ModelGecisWorker("", self.aktif_model)
        self.gecis_worker.log_sinyal.connect(self.log_yaz)
        self.gecis_worker.bitti_sinyal.connect(self.gecis_tamamlandi)
        self.gecis_worker.start()

    def model_degistir(self, yeni_model):
        if not yeni_model or yeni_model == self.aktif_model:
            return
        eski_model = self.aktif_model
        self.aktif_model = yeni_model
        self.gecmis = [SISTEM_TALIMATI]
        self.kilitleri_ac(False)

        self.gecis_worker = ModelGecisWorker(eski_model, yeni_model)
        self.gecis_worker.log_sinyal.connect(self.log_yaz)
        self.gecis_worker.bitti_sinyal.connect(self.gecis_tamamlandi)
        self.gecis_worker.start()

    def gecis_tamamlandi(self, yeni_model):
        self.log_yaz(f"Geçiş tamamlandı • Aktif Model: {yeni_model}")
        self.kilitleri_ac(True)
        self.giris.setFocus()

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

    # --- KÜTÜPHANE AÇILIŞI VE SOHBET İÇİ İNDİRME / İPTAL ---
    def kutuphane_ac(self):
        dlg = KutuphaneDialog(self, self.aktif_model, self.menuyu_guncelle)
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.indirilecek_hedef:
            self.sohbette_model_indir(dlg.indirilecek_hedef)

    def sohbette_model_indir(self, model_adi):
        self.kilitleri_ac(False)
        self.onceki_aktif_model = self.aktif_model

        terminal_karti = TerminalBalonu(model_adi)
        terminal_karti.setMaximumWidth(660)
        self.aktif_terminal_karti = terminal_karti

        satir = QHBoxLayout()
        satir.setContentsMargins(0, 0, 0, 0)
        satir.addStretch()
        satir.addWidget(terminal_karti)
        satir.addStretch()

        self.sohbet_duzen.insertLayout(self.sohbet_duzen.count() - 1, satir)
        self.balonlar.append(terminal_karti)
        self.en_alta_kaydir()

        self.indirme_worker = IndirmeWorker(model_adi, self.onceki_aktif_model, self.kullanici_sifresi)
        terminal_karti.iptal_onaylandi_sinyal.connect(self.indirme_worker.iptal_et)
        self.indirme_worker.ilerleme_sinyal.connect(
            lambda b, r, y, s, a: (terminal_karti.guncelle(b, r, y, s, a), self.en_alta_kaydir())
        )
        self.indirme_worker.bitti_sinyal.connect(self.sohbet_indirme_bitti)
        self.indirme_worker.start()

    def sohbet_indirme_bitti(self, model_adi, basarili, iptal_edildi):
        if self.aktif_terminal_karti:
            self.aktif_terminal_karti.islem_kapandi_ui()
            self.aktif_terminal_karti = None

        self.menuyu_guncelle()

        if basarili:
            self.kilitleri_ac(True)
            yukluler = [self.model_combo.itemText(i) for i in range(self.model_combo.count())]
            eslesen = next((m for m in yukluler if m == model_adi or m.startswith(model_adi + ":")), None)
            if eslesen:
                self.aktif_model = ""
                self.model_combo.setCurrentText(eslesen)
            else:
                self.giris.setFocus()
        else:
            if self.onceki_aktif_model:
                self.gecis_worker = ModelGecisWorker("", self.onceki_aktif_model)
                self.gecis_worker.log_sinyal.connect(self.log_yaz)
                self.gecis_worker.bitti_sinyal.connect(self.gecis_tamamlandi)
                self.gecis_worker.start()
            else:
                self.kilitleri_ac(True)
                self.giris.setFocus()

    def closeEvent(self, event):
        self.kilitleri_ac(False)
        self.log_yaz(f"{self.aktif_model} boşaltılıyor ve Ollama servisi kapatılıyor...")
        QApplication.processEvents()
        if self.aktif_model:
            subprocess.run(["ollama", "stop", self.aktif_model], capture_output=True)
        if self.kullanici_sifresi:
            komut = f'echo "{self.kullanici_sifresi}" | sudo -S systemctl stop ollama'
            subprocess.run(komut, shell=True, capture_output=True)
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = AnaPencere()
    pencere.show()
    sys.exit(app.exec())
