"""Evidence-first analysis scaffold; no external AI calls or publication."""
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit
from datetime import date

ENGINES = ['turkey_benchmark','economic_impact','policy_options','problem_detection','solution_design','market_intelligence','investment_analysis','technology_transfer','institutional_analysis','scientific_review','editorial','impact_simulator','counterarguments']

def number(v):
    try: n=Decimal(str(v))
    except (InvalidOperation, ValueError): raise ValueError('Geçersiz sayı')
    if not n.is_finite() or n<0: raise ValueError('Sonlu ve negatif olmayan sayı gerekli')
    return n

def observation(x):
    for k in ('metric','unit','region','period','method','source'):
        if not isinstance(x.get(k),str) or not x[k].strip(): raise ValueError('Eksik gözlem alanı: '+k)
    u=urlsplit(x['source'])
    if u.scheme!='https' or not u.hostname or u.username or u.password: raise ValueError('HTTPS kaynak gerekli')
    return {**x,'value':str(number(x['value']))}

def compare(a,b):
    a,b=observation(a),observation(b)
    if b['region']!='Türkiye' or a['region']=='Türkiye': raise ValueError('Dünya ve Türkiye gözlemi gerekli')
    keys=('metric','unit','period','method')
    mismatch=[k for k in keys if a[k]!=b[k]]
    if mismatch: return {'status':'incomparable','differences':mismatch,'world':a,'turkey':b}
    av,bv=number(a['value']),number(b['value'])
    return {'status':'comparable_unverified','world':a,'turkey':b,'difference':str(bv-av),'percent_difference':str((bv-av)/av*100) if av else None}

def scenario(cost, share, reduction, extra=0):
    c,s,r,e=map(number,(cost,share,reduction,extra))
    if s>100 or r>100: raise ValueError('Yüzde 0–100 olmalı')
    saving=c*s*r/10000-e
    return {'status':'hypothetical','baseline':str(c),'net_saving':str(saving),'new_cost':str(c-saving),'unit':'TL/birim','assumption':'Üretim miktarı ve diğer giderler sabit; gerçek tahmin değildir.'}

def build(record, observations=None, scenarios=None):
    observations=observations or []; scenarios=scenarios or []
    comparisons=[compare(pair['world'],pair['turkey']) for pair in observations]
    simulations=[scenario(**s) for s in scenarios]
    sections={
      'turkey_benchmark':'Türkiye ve dış ülke için aynı dönem, birim, işletme ölçeği ve yöntemle ölçüm topla.',
      'economic_impact':'Birim maliyet, gelir, marj, kur, finansman ve duyarlılık etkisini ayrıştır.',
      'policy_options':'Mevcut durum, gönüllü pilot, altyapı desteği ve alternatif düzenleme seçeneklerini maliyet, fayda, dağılım ve risklerle kıyasla.',
      'problem_detection':'Sorunun nedenini belirtilerinden ayır; nedensellik iddialarını kanıtla.',
      'solution_design':'Küçük ve büyük üreticiye ayrı uygulama seçenekleri, pilot ve başarı ölçütleri oluştur.',
      'market_intelligence':'Üretici, toptan ve perakende fiyatlarını ayrı izle; arz, talep, stok, dış ticaret ve pazar erişimini değerlendir.',
      'investment_analysis':'CAPEX, OPEX, işletme sermayesi, geri ödeme ve alternatif senaryoları hesapla.',
      'technology_transfer':'İklim, ölçek, bakım, altyapı, uzmanlık ve mevzuat uygunluğunu incele.',
      'institutional_analysis':'Kurum yetkisini güncel resmi kaynakla doğrula; koordinasyon seçenekleri oluştur.',
      'scientific_review':'Örneklem, araştırma tasarımı, belirsizlik, çıkar çatışması ve dış geçerliliği incele.',
      'editorial':'Özgün Türkçe makale: dünya bulgusu, Türkiye verisi, nedenler, seçenekler, riskler, kaynaklar.',
      'impact_simulator':'Varsayımları açıkça etiketle; düşük, orta, yüksek senaryoları ayrı göster.',
      'counterarguments':'Karşı kanıt, alternatif açıklama, kaybeden gruplar ve başarısızlık koşullarını incele.'}
    return {'record_id':record['id'],'title':record['title'],'category':record['category'],'source':record['url'],'status':'analysis_draft','publish_enabled':False,'comparisons':comparisons,'scenarios':simulations,'engines':sections,'missing':['Bağımsız kaynak doğrulaması','Türkiye verisinin güncelliği ve yöntem doğrulaması','Editör onayı'] + ([] if comparisons else ['Karşılaştırılabilir dünya ve Türkiye gözlemleri']), 'article_outline':['Dünya bulgusu','Türkiye karşılaştırması','Ekonomik etki','Çözüm ve politika seçenekleri','Riskler ve karşı görüşler','Pilot ve ölçüm planı','Kaynaklar'], 'outputs':['makale taslağı planı','politika raporu planı','ekonomik senaryolar','grafik verileri','proje planı','video senaryosu planı']}
