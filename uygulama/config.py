"""Uygulama varsayılanları."""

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
