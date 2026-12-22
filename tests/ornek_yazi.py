"""Testlerin ortak yazısı: kod süzgecinden geçen, sayısız, her konuya uyan makale (model çıktısı yerine)."""
from __future__ import annotations

UYGUN = {"verdict": "uygun", "issues": []}
_METIN = {
    "arastirma": "Araştırmacılar suyu kök bölgesine borularla veren düzeni alışılmış karık sulamayla aynı tarlada karşılaştırdı. Bitkiler aynı tarihte "
                 "ekildi, aynı gübreyi aldı; değişen yalnız suyun toprağa veriliş biçimiydi. Boruyla sulanan parsellerde bitki daha az su tüketti, "
                 "ürün ise azalmadı. Fark özellikle yazın en sıcak haftalarında belirginleşti.",
    "isleyis": "Karık sulamada suyun bir bölümü yüzeyden buharlaşır, bir bölümü de köklerin ulaşamadığı derinliğe iner. Boru ise suyu damla damla kökün "
               "yanına bırakır. Toprak sürekli nemli kalır, ama göllenmez; bitki susuzluk çekmeden daha az suyla yetinir. Gübre de aynı borudan "
               "verildiğinde bitkinin alabileceği yere ulaşır.",
    "neden": "Sorun tarladan önce satış düzeninde başlıyor. Ürün aynı haftalarda hasat edildiği için pazara topluca iniyor ve alıcı sayısı az kalıyor. "
             "Bekletecek yeri olmayan üretici ilk fiyata razı oluyor. Bir sonraki yıl aynı ürünü daha dar alanda ekiyor, bu kez de fiyat yükselip "
             "tüketiciyi zorluyor.",
    "cozum": "Araştırmalar depolamanın bu düğümü gevşettiğini gösteriyor. Ürününü ortak depoda bekleten üretici satışı yıla yayabildi ve gelirini artırdı. "
             "Sözleşmeli üretim ise ekimden önce alıcıyı belli ettiği için fiyattaki sert iniş çıkışı yumuşattı. İki yol birbirini tamamlıyor: biri "
             "zamanı, öteki alıcıyı güvenceye alıyor. Pazara yayılan ürün tüketicinin ödediği fiyatı da dengeliyor.",
    "baglanti": "Benzer denemeler başka ülkelerde de aynı yöne işaret ediyor. Kurak bölgede yapılan çalışmada kazanç daha büyük, yağışlı bölgede daha "
                "küçük çıktı. Koşullar değişse de ortak nokta aynı kaldı: suyu ve ürünü doğru zamanda yöneten işletme daha az kayıp yaşıyor. Bu ayrım, "
                "yöntemin en çok suyu kıt olan yerlerde işe yaradığını düşündürüyor.",
    "fayda": "Daha az su çekmek, pompayı daha az çalıştırmak demek. Enerji gideri düşen işletme aynı kuyuyla daha geniş alanı sulayabilir. Yeraltı suyu "
             "korunduğunda komşu tarlalar da rahatlar. Yaprakların kuru kalması bazı hastalıkların yayılmasını yavaşlatabilir, işçilik de sulama "
             "döneminde hafifleyebilir. Suyun toprakta dengeli kalması toprağın yapısını da koruyabilir; yüzeyde kabuk bağlamayan tarla sonraki "
             "ekime daha hazır girebilir.",
    "uygulama": "Türkiye'de yöntem, suyun kısıtlı olduğu ovalarda tarlasını zaten boruyla sulayan işletmelerden başlayabilir. İlk yıl tarlanın yalnız bir "
                "bölümü ayrılıp iki yöntem yan yana izlenebilir. Sulama birlikleri ve ziraat odaları boru serme makinesini ortak kullandırabilir; tarım il "
                "müdürlükleri de gün gün sulama çizelgesi hazırlayabilir. Çukurova'da sıra arası geniş ürünler bu düzene kolay uyum sağlayabilir. "
                "Sonuç hasatta tartılıp komşu çiftçilerle paylaşıldığında yöntem köyden köye yayılabilir.",
}
_PLAN = {**dict.fromkeys(("arastirma", "kesif"), ("arastirma", "isleyis", "baglanti", "fayda", "uygulama")), "sorun": ("neden", "cozum", "baglanti", "fayda", "uygulama")}
_BASLIK = {"arastirma": "Aynı tarla, daha az su", "isleyis": "Su kökün yanında kalıyor", "neden": "Ürün pazara aynı haftada iniyor",
           "cozum": "Ortak depo satışı yıla yayıyor", "baglanti": "Kurak bölgede kazanç büyüyor", "fayda": "Pompa daha az çalışıyor",
           "uygulama": "Boruyla sulayan ovalar ilk aday"}


def yazi(plan: str = "arastirma", kaynak=(1,), ek: str = "", **degis) -> dict:
    """Süzgeçten geçen yazı. ek: ilk bölüme eklenen cümle (ör. sayı denemek için); degis: üst alanları değiştirir."""
    bolumler = [{"tur": t, "ara_baslik": _BASLIK[t], "metin": _METIN[t] + (" " + ek if ek and i == 0 else ""), "kaynak": list(kaynak)}
                for i, t in enumerate(_PLAN[plan])]
    return {"baslik": "Suyu kökün yanına veren tarla daha az su tüketti",
            "giris": "Suyu tarlanın yüzeyine değil kökün yanına veren düzen, ürünü azaltmadan su tüketimini düşürdü. Kuraklığın sıklaştığı yıllarda bu "
                     "sonuç, suyu biten kuyuların ve yükselen enerji giderinin karşısına uygulanabilir bir yol koyuyor. Araştırmalar birlikte okunduğunda "
                     "kazancın nereden geldiği de görülüyor.",
            "bolumler": bolumler,
            "sonuc": "Suyu ve satışı doğru zamanda yönetmek, daha çok girdi kullanmaktan daha etkili olabiliyor. Küçük bir alanda başlayan uygulama, "
                     "sonuç alındıkça bütün işletmeye yayılabilir.",
            "turkiye_ozeti": "Yöntem, Türkiye'de suyu kısıtlı ovalarda enerji giderini ve su tüketimini azaltabilir. Tarlasını boruyla sulayan işletmeler "
                             "küçük bir bölümle başlayabilir. Makinenin sulama birlikleri eliyle ortak kullanılması küçük üreticinin de yararlanmasını "
                             "sağlayabilir.", **degis}
