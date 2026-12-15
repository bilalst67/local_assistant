"""Ollama CLI indirme çıktısını ilerleme sinyallerine dönüştürür."""

import re


def consume_pull_output(stdout, hedef_model, ilerleme_gonder, iptal_edildi):
    tampon = b""
    son_yuzde_satiri_mi = False
    son_durum_satiri = ""

    while not iptal_edildi():
        bayt = stdout.read(1)
        if not bayt:
            return
        if bayt not in (b"\r", b"\n"):
            tampon += bayt
            continue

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
            ilerleme_gonder(f"⬇ İndiriliyor: {hedef_model}", "#58a6ff", yuzde, satir, son_yuzde_satiri_mi)
            son_yuzde_satiri_mi = True
            son_durum_satiri = ""
        else:
            ayni_durum = satir == son_durum_satiri
            son_durum_satiri = satir
            ilerleme_gonder(f"⬇ İndiriliyor: {hedef_model}", "#58a6ff", -1, satir, ayni_durum)
            son_yuzde_satiri_mi = False
