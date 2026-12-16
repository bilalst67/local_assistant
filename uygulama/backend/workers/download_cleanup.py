"""İptal edilmiş model indirmelerinin temizleme akışı."""

from ...services.ollama_service import yarim_kalan_dosyalari_temizle


class DownloadCleanupMixin:
    def _iptal_temizligi_yap(self):
        self.ilerleme_sinyal.emit(
            f"⚠ İptal Edildi: {self.hedef_model}", "#d29922", 0,
            "İndirme kullanıcı tarafından durduruldu. Yarım kalan dosyalar temizleniyor...", False
        )
        try:
            silinen = yarim_kalan_dosyalari_temizle(self.hedef_model)
        except RuntimeError as hata:
            self.ilerleme_sinyal.emit(
                f"✕ Temizlik Başarısız: {self.hedef_model}", "#f85149", 0,
                str(hata), False
            )
            self.bitti_sinyal.emit(self.hedef_model, False, True)
            return
        self.ilerleme_sinyal.emit(
            f"✕ İptal Edildi ve Temizlendi: {self.hedef_model}", "#f85149", 0,
            f"Temizlik tamamlandı ({silinen} geçici parça silindi).", False
        )
        self.bitti_sinyal.emit(self.hedef_model, False, True)
