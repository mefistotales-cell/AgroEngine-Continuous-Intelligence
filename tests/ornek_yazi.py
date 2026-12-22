"""Testlerin ortak yazısı: kod süzgecinden geçen, sayısız, her konuya uyan bilimsel makale (model çıktısı yerine)."""
from __future__ import annotations

from app.makale import PLANLAR

UYGUN = {"verdict": "uygun", "issues": []}
_METIN = {
    "yontem": "İncelenen çalışmada suyu kök bölgesine borularla veren düzen, alışılmış karık sulamayla aynı tarlada karşılaştırılmıştır {n}. Bitkiler aynı "
              "tarihte ekilmiş ve aynı gübreyi almıştır; değişen yalnız suyun toprağa veriliş biçimidir. Su tüketimi, ürün miktarı ve toprak nemi "
              "gelişme dönemi boyunca ölçülmüştür {n}. Aynı düzen başka bir bölgede ikinci bir ürünle yinelenmiştir.",
    "bulgular": "Boruyla sulanan parsellerde su tüketimi azalmış, ürün miktarı değişmemiştir {n}. Fark en çok yazın sıcak haftalarında belirginleşmiştir. "
                "Benzer denemelerde kurak bölgede kazanç daha büyük, yağışlı bölgede daha küçük bulunmuştur {n}. Koşullar değişse de sonucun yönü aynı "
                "kalmıştır. Verim kaybı görülmemesi, azalan suyun bitkinin kullanmadığı bölümden geldiğini göstermektedir.",
    "neden": "Sorun satış düzeninde başlamaktadır: ürün aynı haftalarda hasat edildiği için pazara topluca inmekte ve alıcı sayısı az kalmaktadır {n}. "
             "Bekletecek yeri olmayan üretici ilk fiyata razı olmaktadır. İzleyen yıl aynı ürün daha dar alanda ekilmekte, bu kez de fiyat yükselip "
             "tüketiciyi zorlamaktadır {n}.",
    "cozum": "Araştırmalar depolamanın bu düğümü gevşettiğini göstermektedir. Ürününü ortak depoda bekleten üretici satışı yıla yaymış ve gelirini "
             "artırmıştır {n}. Sözleşmeli üretim ise ekimden önce alıcıyı belirlediği için fiyattaki dalgalanmayı azaltmıştır {n}. İki yol birbirini "
             "tamamlamaktadır: biri zamanı, öteki alıcıyı güvenceye almaktadır. Pazara yayılan ürün tüketicinin ödediği fiyatı da dengelemektedir. "
             "Her iki yol da küçük üreticinin pazarlık gücünü artırmaktadır.",
    "tartisma": "Karık sulamada suyun bir bölümü yüzeyden buharlaşır, bir bölümü de köklerin ulaşamadığı derinliğe iner. Suyun kök bölgesine azar azar "
                "verilmesi bu iki kaybı birlikte azaltmaktadır {n}. Benzer denemeler başka ülkelerde de aynı yöne işaret etmektedir {n}. Kazancın "
                "kurak bölgede büyümesi, yöntemin en çok suyun kıt olduğu yerlerde etkili olduğunu göstermektedir.",
    "turkiye": "Yöntemin Türkiye'de suyu kısıtlı ovalarda uygulanması hâlinde ürün korunurken sulama suyunun azalması beklenir. Daha az su çekilmesi "
               "pompa enerjisi giderini düşürebilir; aynı kuyuyla daha geniş alan sulanabilir. Yeraltı suyunun korunması komşu tarlalara da yarar "
               "sağlayabilir. İlk yıl en belirgin sonuç enerji giderinde görülür; izleyen yıllarda kuyu seviyesindeki düşüşün yavaşlaması beklenir. "
               "Yöntem yaygınlaştıkça kazanılan suyla ikinci ürün ekilebilir. Etkinin öncelikle sıra arası geniş ürünlerde ve Çukurova'da görülmesi "
               "öngörülür.",
    "uygulama": "Uygulama, tarlasını zaten boruyla sulayan işletmelerden başlayabilir. İlk yıl tarlanın bir bölümü ayrılıp iki yöntem yan yana "
                "izlenebilir. Boru serme makinesi sulama birlikleri ve ziraat odaları eliyle ortak kullandırılabilir; tarım il müdürlükleri gün gün "
                "sulama çizelgesi hazırlayabilir. Sonucun hasatta tartılması ve komşu üreticilerle paylaşılması yayılımı hızlandırabilir.",
}


def yazi(plan: str = "arastirma", kaynak=(1,), ek: str = "", **degis) -> dict:
    """Süzgeçten geçen makale. kaynak: bölümlerde anılan numaralar; ek: ilk bölüme eklenen cümle (ör. sayı denemek için); degis: üst
    alanları değiştirir."""
    atif = f"[{', '.join(map(str, kaynak))}]"
    bolumler = [{"tur": t, "metin": _METIN[t].format(n=atif) + (" " + ek if ek and i == 0 else "")} for i, t in enumerate(PLANLAR[plan])]
    return {"baslik": "Kök bölgesi sulamasının su tüketimi ve ürün miktarına etkisi",
            "oz": f"Bu makalede suyun tarla yüzeyi yerine kök bölgesine verilmesinin su tüketimi ve ürün miktarına etkisi incelenmiştir. Yöntem su "
                  f"tüketimini azaltmış, ürünü düşürmemiştir {atif}. Türkiye'de suyu kısıtlı ovalarda uygulanması hâlinde sulama suyunun ve enerji "
                  "giderinin azalması beklenir.",
            "anahtar_kelimeler": ["sulama", "su tüketimi", "kök bölgesi"],
            "giris": "Sulama suyunun önemli bir bölümü bitkiye ulaşmadan kaybolur. Kuraklığın sıklaştığı yıllarda bu kayıp, azalan yeraltı suyunun ve "
                     "yükselen enerji giderinin başlıca nedenlerinden biridir. Suyun kök bölgesine verilmesi kaybı azaltan yöntemlerden biridir. Bu "
                     "makalenin amacı, yöntemin etkisini araştırma sonuçlarını karşılaştırarak ortaya koymaktır.",
            "bolumler": bolumler,
            "sonuc": "Suyun ve satışın doğru zamanda yönetilmesi, daha çok girdi kullanmaktan daha etkili olmaktadır. Küçük bir alanda başlayan "
                     "uygulama, sonuç alındıkça bütün işletmeye yayılabilir. Türkiye'de öncelik, suyun en kıt olduğu ovalara verilebilir.",
            "turkiye_ozeti": "Yöntemin Türkiye'de suyu kısıtlı ovalarda uygulanması hâlinde enerji giderinin ve su tüketiminin azalması beklenir. Tarlasını "
                             "boruyla sulayan işletmeler küçük bir bölümle başlayabilir. Makinenin sulama birlikleri eliyle ortak kullanılması küçük "
                             "üreticinin de yararlanmasını sağlayabilir.", **degis}
