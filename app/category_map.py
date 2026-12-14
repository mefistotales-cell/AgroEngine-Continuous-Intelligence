"""Single site category contract; topic routes are reviewable suggestions."""
CATEGORIES=frozenset(("dunyadan","teknoloji","arastirma","sorunlar","yapilmasi-gerekenler","destekler-ve-mevzuat","hava-ve-iklim","muhasebe-ve-vergi","b-recete"))
TOPIC_ROUTES={"crops":"arastirma","livestock":"arastirma","feed":"arastirma","inputs":"arastirma","finance":"arastirma","market":"arastirma","machinery":"teknoloji","technology":"teknoloji","production":"arastirma","consumption":"arastirma","trade":"arastirma","economics":"arastirma","policy":"destekler-ve-mevzuat","science":"arastirma"}
LABEL_TOPICS={"Tarım":"crops","Hayvancılık":"livestock","Gübre":"inputs","Zirai ilaç":"inputs","Yem":"feed","Tarımsal kredi ve finansman":"finance","Tarım teknolojileri":"technology","Pazar ve pazarlama":"market","İthalat ve ihracat":"trade","Tarım ekonomisi":"economics","Tarım politikaları ve destekler":"policy","Bilimsel araştırmalar ve AR-GE":"science","Tarım makineleri":"machinery","Enerji ve su yönetimi":"technology","Kooperatifçilik ve üretim modelleri":"production"}
def category(topic,region,editorial_intent=None):
    topic=LABEL_TOPICS.get(topic,topic)
    if topic not in TOPIC_ROUTES:raise ValueError("Unknown topic")
    if editorial_intent is not None:
        if editorial_intent not in CATEGORIES:raise ValueError("Unknown site category")
        return editorial_intent
    if region!="Türkiye" and topic not in ("science","technology","machinery"):return "dunyadan"
    return TOPIC_ROUTES[topic]

import re,unicodedata
from html import unescape
# Sıra eşitlik bozucudur (bugünkü sıra). "arastirma" en sondadır: yalnız gerçek araştırma sözcükleri tutarsa verilir.
RULES={
 "sorunlar":("zarar","kriz","borç","icra","konkordato","maliyet artışı","enflasyon","pahalılık","girdi maliyeti","yükseliş","zam","fiyat düşüşü","mağdur","eylem","protesto","satılamadı","ödenmedi",
             "ihmal","mahrum","alarm","kayıt dışı","rekabet ihlali","atık","kirlilik"),
 "destekler-ve-mevzuat":("destek","hibe","prim","kredi","faizsiz","yönetmelik","tebliğ","Resmî Gazete","mevzuat","başvuru",
                         "ceza","para cezası","Rekabet Kurumu","soruşturma","yasak","kanun","karar","liste"),
 "hava-ve-iklim":("kuraklık","don","sel","dolu","yağış","sıcak hava","iklim","zirai don"),
 "muhasebe-ve-vergi":("vergi","KDV","stopaj","müstahsil","e-fatura","e-müstahsil","beyanname"),
 "teknoloji":("drone","sensör","yapay zekâ","otonom","akıllı tarım","robot","uydu"),
 "yapilmasi-gerekenler":("öneri","çözüm","yapılmalı","çözüm modeli","örnek model","örnek uygulama"),
 "arastirma":("araştırma","çalışma","deneme","bilimsel","AR-GE","üniversite","enstitü"),
}
# Yaptırım haberi (ceza, soruşturma) "sorunlar" ile berabere kalırsa mevzuat haberi sayılır; tek istisna budur.
SANCTION_TERMS=("ceza","para cezası","soruşturma")
# Piyasa ve ticaret haberleri için kategori açılmaz; kural tutmazsa gerekçe olarak konu adı yazılır, editör seçer.
MARKET_TRADE_TERMS={"trade":("ihracat","ithalat","export","import"),"market":("fiyat","piyasa","rekor","gerileme","geriledi")}
EDITOR_CHOICE="editor_choice"
def normalize(value):
    value=unescape(re.sub(r"<[^>]*>"," ",value or "")).casefold().replace("ı","i")
    value="".join(c for c in unicodedata.normalize("NFKD",value) if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+",value))
# Dar ek: bu kökler yalnız sayılan biçimlerle eşleşir (normalize edilmiş). "kararlı", "cezaevi", "yasaklanacak" eşleşmez.
NARROW={
 "ceza":("ceza","cezasi","cezalar","cezalari","cezaya","cezada","cezadan","cezanin","cezayi","cezalara","cezalarin"),
 "karar":("karar","karari","kararin","karara","kararda","karardan","kararlar","kararlari","kararlarin","kararlara"),
 "liste":("liste","listesi","listesini","listesinde","listeler","listeleri","listede","listeye","listenin"),
 "yasak":("yasak","yasagi","yasaga","yasagin","yasaklar","yasaklari","yasaklarin"),
}
# Önceki sözcük bu ise terim sayılmaz: "fiyat listesi" resmî ilan değil; "Tarım Kredi" kurum adıdır, kredi desteği değil;
# "sigorta primi" destek primi değil.
EXCLUDE_BEFORE={"liste":("fiyat",),"kredi":("tarim",),"prim":("sigorta",)}
# Yalnız Türkiye haberinde geçerli terimler (dünya haberinin davranışı değişmez)
TURKEY_ONLY=("alarm",)
def _dedupe_roots(hits):
    """Aynı kökten gelen terimler tek isabet: 'ceza' ve 'para cezası' birlikte tutarsa bir sayılır."""
    norm={h:normalize(h) for h in hits}
    return [h for h in hits if not any(o!=h and norm[o]!=norm[h] and norm[o] in norm[h].split() + [w[:len(norm[o])] for w in norm[h].split()] for o in hits)]
def _hits(cat_terms,tokens,title_tokens,region="Türkiye"):
    hits=[]
    for term in cat_terms:
        if term in TURKEY_ONLY and region!="Türkiye":continue
        parts=normalize(term).split()
        def match(t,p):
            if p in NARROW:return t in NARROW[p]
            return t==p or (p in ("kriz","eylem") and t.startswith(p) and t[len(p):] in ("i","in","e","de","den","ler","leri","lerin","lerde","lerden","ine","inde","inden","lerle","imiz","iniz")) or (p not in ("kriz","eylem") and ((len(p)>=4 and p not in ("prim","dolu") and t.startswith(p)) or (p in ("zam","don","sel","kdv","prim","dolu") and t.startswith(p) and t[len(p):] in ("lar","ler","da","de","dan","den","i","in","a","e","lari","leri","ina","ine","inda","inde","larini","lerini","larindan","lerinden","indan","inden"))))
        words=title_tokens if term in ("kriz","eylem") else tokens
        if term=="yükseliş" and not any(w.startswith(("maliyet","girdi","gubre","yem","mazot")) for w in tokens):continue
        before=EXCLUDE_BEFORE.get(normalize(term),())
        if any(all(match(t,p) for t,p in zip(words[i:i+len(parts)],parts)) and not (term=="eylem" and i+1<len(words) and words[i+1].startswith("plan"))
               and not (before and i>0 and words[i-1] in before) for i in range(len(words)-len(parts)+1)):hits.append(term)
    return _dedupe_roots(hits)
def classify(title,summary,region,source_topics=()):
    """İsabet sayısı en yüksek kategori; eşitlikte RULES sırası. Türkiye haberinde kural tutmazsa kategori önerilmez
    (suggested_category=None): editör seçer. "Dünyadan" davranışı değişmez. Yayın kapalı, inceleme zorunlu."""
    tokens=normalize((title or "")+" "+(summary or "")).split()
    title_tokens=normalize(title).split()
    scores={cat:h for cat,terms in RULES.items() if (h:=_hits(terms,tokens,title_tokens,region))}
    if scores:
        order=list(RULES)
        best=max(len(h) for h in scores.values())
        tied=[c for c in order if c in scores and len(scores[c])==best]
        cat=tied[0]
        if cat=="sorunlar" and "destekler-ve-mevzuat" in tied and any(t in SANCTION_TERMS for t in scores["destekler-ve-mevzuat"]):
            cat="destekler-ve-mevzuat"
        if region=="Türkiye" or cat!="arastirma":
            return {"suggested_category":cat,"category_reason":scores[cat],"category_review_required":True}
    if region!="Türkiye":
        return {"suggested_category":"dunyadan","category_reason":["region_fallback"],"category_review_required":True}
    reason=[EDITOR_CHOICE]
    for topic,terms in MARKET_TRADE_TERMS.items():
        if _hits(terms,tokens,title_tokens):
            reason.append(topic)
            break
    return {"suggested_category":None,"category_reason":reason,"category_review_required":True,"category_editor_choice":True}

# Independent research topic classification, with publisher tags only as fallback.
TOPIC_TERMS={
 "feed":("yem","silaj","forage","animal feed","ração","pienso","futtermittel","fourrage"),
 "inputs":("gübre","fertilizer","fertiliser","fertilizante","engrais","dünger","zirai ilaç","pesticide"),
 "livestock":("hayvancılık","süt","sığır","dairy","cattle","livestock","leite","ganadería","milch","élevage"),
 "crops":("buğday","mısır","pamuk","wheat","maize","soybean","trigo","cultivos","weizen"),
 "machinery":("traktör","tractor","harvester","biçerdöver","machinery"),
 "technology":("drone","sensör","sensor","robot","yapay zekâ","precision agriculture","artificial intelligence"),
 "finance":("kredi","finansman","borç","loan","credit","debt","crédito"),
 "market":("fiyat","pazar","price","market","precio","preço","prix"),
 "trade":("ihracat","ithalat","export","import","exportação","exportación","export markets","import markets"),
 "economics":("maliyet","kârlılık","profit","cost","rentabilidad","custos"),
 "policy":("destek","hibe","mevzuat","yönetmelik","subsidy","regulation","policy","grant"),
 "science":("araştırma","bilimsel","research","study","trial","pesquisa","estudio"),
 "consumption":("tüketim","consumption","consumer demand","consumo"),
 "production":("üretim","verim","hasat","production","yield","harvest","produção"),
}
def classify_topic(title,summary,source_topics=()):
    words=normalize((title or "")+" "+(summary or "")).split()
    scores={}
    for topic,terms in TOPIC_TERMS.items():
        hits=[]
        for term in terms:
            parts=normalize(term).split()
            if any(all(w==p or (len(p)>=4 and w.startswith(p)) for w,p in zip(words[i:i+len(parts)],parts)) for i in range(len(words)-len(parts)+1)):
                hits.append(term)
        if hits:scores[topic]=hits
    if scores:
        topic=max(scores,key=lambda t:len(scores[t]))
        return {"topic":topic,"topic_reason":scores[topic],"topic_review_required":True}
    topic=next((t for t in source_topics if t in TOPIC_ROUTES),"production")
    return {"topic":topic,"topic_reason":["publisher_fallback"],"topic_review_required":True}


# Agricultural vocabulary for general-news feeds (filter: "agri_only"). Title-only, normalized.
AGRI_TERMS=(r"\b(?:tarim\w*|ciftci\w*|hayvancilik\w*|zirai\w*|ziraat\w*|hasat\w*|rekolte\w*|gubre\w*|yem(?:i|in|e|de|den|ler|leri|lerin)?|yem fiyat\w*|tohum\w*|sulama\w*|sera(?:lar|da|larda|lari|ci\w*)?|besici\w*|buyukbas\w*|kucukbas\w*|sut(?:u|un|e|te|ten|ler)?|cig sut|bugday\w*|misir (?:hasad|fiyat|uretim|ekim|tarla|ithal|silaj)\w*|pamuk\w*|arpa(?:nin|ya|da)?|findik\w*|narenciye\w*|zeytin\w*|meyve\w*|sebze\w*|tavuk\w*|yumurta\w*|kirmizi et|tmo|tigem|tkdk|cks|kooperatif\w*|kirsal\w*|agricult\w*|farm\w*|crop\w*|livestock|harvest\w*|fertili\w*"
            # Küresel kaynaklar (Küresel 1000 Aşama 2): İngilizce ve birkaç Avrupa dili; çok anlamlı sözcükler (plant, seed,
            # food, bee, agri- — Türkçe "Ağrı") bilerek yok, yalnız tarıma özgü biçimler.
            r"|wheat|maize|soybeans?|soya|barley|sorghum|cereals?|grains?|rice (?:crop|price|export|import|yield|production)\w*"
            r"|dairy|milk|cattle|beef|pork|pigs?|hogs?|poultry|broilers?|sheep|goats?|fodder|forage|pastures?|silage|feedlots?"
            r"|irrigat\w*|soils?|drought\w*|pesticid\w*|herbicid\w*|fungicid\w*|insecticid\w*|agronom\w*|agroecolog\w*"
            r"|agrifood\w*|agritech\w*|agribusiness\w*|horticultur\w*|orchards?|vineyards?|viticultur\w*|aquacultur\w*"
            r"|fisheries|beekeep\w*|honey|veterinar\w*|tractors?|food security|food prices?|olive oil|sugar beets?|cotton"
            r"|rural|landwirt\w*|agricol\w*|agrari\w*|recolte\w*|elevage|cosecha\w*)\b")
# Kişi adı olarak "Çiftçi" (ör. "İçişleri Bakanı Çiftçi", "Bakan Çiftçi'ye"): bu kalıp eşleşmeden önce çıkarılır;
# başlıkta ayrıca tarım terimi varsa (ör. "çiftçilere destek") yine tarımdır.
KISI_CIFTCI=r"\bbakan(?:i)? (?:mustafa )?ciftci(?:ye|nin|den|yi)?\b"
def is_agricultural(title):
    return bool(re.search(AGRI_TERMS,re.sub(KISI_CIFTCI," ",normalize(title or ""))))
