"""UI iş parçacıklarını bloklamayan Ollama işçileri."""

import os
import re
import shutil
import subprocess
import time
import urllib.request

import ollama
from PyQt6.QtCore import QThread, pyqtSignal

from ..config import YEDEK_ACIKLAMALAR
from ..services.ollama_service import yarim_kalan_dosyalari_temizle, yuklu_modelleri_getir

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
