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
