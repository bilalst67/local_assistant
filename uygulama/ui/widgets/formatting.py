"""Asistan yanıtlarını zengin metne dönüştürür."""

import html
import re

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
