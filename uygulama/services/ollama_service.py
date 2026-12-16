"""Ollama ve model depolama erişim yardımcıları."""

import glob
import os
import subprocess

import ollama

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

def yarim_kalan_dosyalari_temizle(model_adi):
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
                    try:
                        islem = subprocess.run(
                            ["pkexec", "rm", "-f", dosya],
                            capture_output=True, text=True
                        )
                    except OSError as hata:
                        raise RuntimeError(
                            f"Yetkili dosya temizliği başlatılamadı: {hata}"
                        ) from hata
                    if islem.returncode != 0:
                        detay = islem.stderr.strip() or f"Çıkış kodu: {islem.returncode}"
                        raise RuntimeError(
                            f"Yetkili dosya temizliği başarısız: {detay}"
                        )
                    temizlenen += 1
                except FileNotFoundError:
                    continue
                except OSError as hata:
                    raise RuntimeError(f"Geçici dosya silinemedi: {hata}") from hata
    subprocess.run(["ollama", "rm", model_adi], capture_output=True)
    return temizlenen
