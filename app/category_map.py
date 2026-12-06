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
RULES={
 "sorunlar":("zarar","kriz","borç","icra","konkordato","maliyet artışı","zam","fiyat düşüşü","mağdur","eylem","protesto","satılamadı","ödenmedi"),
 "destekler-ve-mevzuat":("destek","hibe","prim","kredi","faizsiz","yönetmelik","tebliğ","Resmî Gazete","mevzuat","başvuru"),
 "hava-ve-iklim":("kuraklık","don","sel","dolu","yağış","sıcak hava","iklim","zirai don"),
 "muhasebe-ve-vergi":("vergi","KDV","stopaj","müstahsil","e-fatura","e-müstahsil","beyanname"),
 "teknoloji":("drone","sensör","yapay zekâ","otonom","akıllı tarım","robot","uydu"),
 "yapilmasi-gerekenler":("öneri","çözüm","yapılmalı","model","örnek uygulama"),
}
def normalize(value):
    value=unescape(re.sub(r"<[^>]*>"," ",value or "")).casefold().replace("ı","i")
    value="".join(c for c in unicodedata.normalize("NFKD",value) if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+",value))
def classify(title,summary,region,source_topics=()):
    tokens=normalize((title or "")+" "+(summary or "")).split()
    for cat,terms in RULES.items():
        hits=[]
        for term in terms:
            parts=normalize(term).split()
            def match(t,p):
                return t==p or (len(p)>=4 and t.startswith(p)) or (p in ("zam","don","sel","kdv") and t.startswith(p) and t[len(p):] in ("lar","ler","da","de","dan","den","i","in","a","e","lari","leri","ina","ine","inda","inde","larini","lerini"))
            if any(all(match(t,p) for t,p in zip(tokens[i:i+len(parts)],parts)) for i in range(len(tokens)-len(parts)+1)):hits.append(term)
        if hits:return {"suggested_category":cat,"category_reason":hits,"category_review_required":True}
    return {"suggested_category":"arastirma" if region=="Türkiye" else "dunyadan","category_reason":["region_fallback"],"category_review_required":True}
