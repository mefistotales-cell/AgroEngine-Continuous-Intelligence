"""Testlerin ortak yazısı: kod süzgecinden geçen, tek sayısı ortak kaynaklarda geçen (yüzde 38), her konuya uyan anlatı (model çıktısı yerine)."""
from __future__ import annotations

from app.makale import PLANLAR

# Onarım sınırını aşan uydurma: cümleler çıkarılmaz, yazara geri gider.
COK_UYDURMA = "Gelir yüzde 77 arttı. Masraf yüzde 78 geriledi. Kuyuların yüzde 79 kadarı doldu."
UYGUN = {"verdict": "uygun", "issues": []}
_METIN = {
    "bulgular": "Yıllar yan yana konunca bir düzen belirdi: baharı serin geçen yıllarda başak doldu, sıcak geçen yıllarda cılız kaldı {n}. Fark kıyıda "
                "silik, iç ovalarda belirgindi. İllerin yüzde 38 kadarında ise ilişki tersine döndü {n}. O illerin ortak yanı erken ekimdi.",
    "neden": "Düğüm toprağın üstünde atılıyor. Arkla gelen su tarlaya yayılır, güneş bir bölümünü daha köke varmadan alıp götürür {n}. Geri kalanın bir "
             "kısmı da köklerin yetişemediği derinliğe iner. Çiftçi bitkisini susuz görünce vanayı biraz daha açar; pompa daha uzun çalışır, kuyu "
             "biraz daha çekilir.",
    "cozum": "Zinciri kıran şey, suyu yaymak yerine kökün dibine damlatmak oldu. Borulu parsellerde tüketim yüzde 38 azaldı, hasat ise yerinde kaldı {n}. "
             "Kazanç en çok yazın kavurucu haftalarında açıldı. Yağışlı bölgede aynı düzen daha az iş gördü; çünkü orada kurtarılacak kayıp zaten "
             "küçüktü {n}. Yöntem, suyun kıymetli olduğu yerde parlıyor.",
    "turkiye": "Aynı düzen Türkiye'de suyu kısıtlı ovalarda uygulanırsa ürün korunurken sulama suyunun azalması beklenir. Pompa daha az çalışacağı için "
               "elektrik faturası hafifleyebilir; artan su komşu parsele yetebilir. İlk yıl fark sayaçta okunur; izleyen yıllarda kuyudaki düşüşün "
               "yavaşlaması beklenir. Yöntem yaygınlaştıkça kurtarılan suyla ikinci ürün gündeme gelebilir.",
    "uygulama": "İşe, borusu zaten serili olan üretici başlayabilir. Tarlasının bir köşesini eski usul bırakırsa iki yolu kendi gözüyle kıyaslayabilir. "
                "Boru serme makinesini sulama birliği alıp sırayla dolaştırabilir. Tarım il müdürlüğü gün gün çizelge verebilir, hasatta iki köşe ayrı "
                "ayrı tartılabilir.",
}
_GIRIS = ("Temmuz ortasında tarlanın kenarında duran biri önce suyun sesini duyar. Ark doludur, su parlayarak akar, herkes işin yolunda olduğunu düşünür. "
          "Akşama doğru toprağın üstü yeniden çatlar. O suyun parası ödenmiştir; bitkinin payına düşen ise sanılandan azdır. Kurak yıllarda bu eksik, "
          "yaprağın ucundan başlayarak kendini gösterir. Köyde konuşulan hep yağmurdur, oysa kaybın önemli bölümü gökyüzünden değil arktan gelir. "
          "Sorun böyle sessizce büyür: önce kuyu derinleşir, sonra masraf, en sonunda da ekilmeyen tarla. "
          "Komşular birbirine bakar, herkes ötekinin pompası susmadan kendininkini kapatmaz. Gece boyunca süren uğultu ovanın olağan sesi olur. "
          "Oysa eskiler aynı toprağı daha az suyla işler, sırayı titizlikle beklerdi. Makine gücü artınca sabır azaldı, alışkanlık değişti. "
          "Bugün genç üretici defterini açtığında en kalın kalemin elektrik olduğunu görür ve ekeceği ürünü ona göre seçer. Kimi mısırdan "
          "vazgeçer, kimi tarlayı kiraya verir. Mesele artık bir parselin değil, bütün köyün meselesidir. "
          "Çözüm arayanlar gözünü uzağa, yeni barajlara dikiyor; hâlbuki aranan şey çoktan tarlanın içinde duruyor.")
_SONUC = ("Bir ovanın geleceği bazen büyük barajlarda değil, parmak kalınlığında bir borunun ucunda saklıdır. Damla küçüktür, ama nereye düşeceğini bilir.")


def yazi(plan: str = "arastirma", kaynak=(1,), ek: str = "", **degis) -> dict:
    """Süzgeçten geçen yazı. kaynak: bölümlerde anılan numaralar; ek: ilk bölüme eklenen cümle (ör. sayı denemek için); degis: üst
    alanları değiştirir."""
    atif = f"[{', '.join(map(str, kaynak))}]"
    bolumler = [{"tur": t, "metin": _METIN[t].format(n=atif) + (" " + ek if ek and i == 0 else "")} for i, t in enumerate(PLANLAR[plan])]
    return {"baslik": "Suyu tarlaya değil köke vermek: kuruyan kuyunun çıkış yolu", "giris": _GIRIS, "bolumler": bolumler, "sonuc": _SONUC, **degis}
