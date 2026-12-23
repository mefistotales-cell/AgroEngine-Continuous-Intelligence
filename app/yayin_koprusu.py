"""Yayın köprüsü: panelde onaylanan yazıyı site deposuna TASLAK istek olarak gönderir (editör kararı, 23 Aralık 2026).

Akış: editör panelde onaylar → köprü `tarimdapusula-brecete` deposunda ayrı bir dalda tek dosya (`taslaklar/oto-<kimlik>.json`) yazar ve
taslak istek açar → editör okur, birleştirir. Köprü birleştirmez, `main` dalına yazmaz, Cloudflare'a dokunmaz. Sözleşme: docs/PUBLISH_BRIDGE.md.

  - Kapalı doğar: ortamda PUBLISH_BRIDGE=on ve SITE_TASLAK_TOKEN birlikte yoksa hiçbir istek atılmaz, yalnız bekleyen sayılır.
  - Yalnız son durumu "onaylandı" olan otomatik yazı gider. Kaynağı okunamayan yazı gitmez.
  - Aynı yazı için tek istek vardır. Editör metni panelde değiştirirse açık taslak güncellenir; onayı geri alırsa istek kapatılır.
    Editörün kapattığı ya da birleştirdiği istek yeniden açılmaz.
  - `_IZINLI` dışındaki hiçbir GitHub adresine istek atılamaz: birleştirme, silme ve `main` dalına yazma yolu kodda yoktur.

Site deposu herkese açıktır: taslak istek de herkese görünür. İstekte editörün adı, panel notu ve gerekçe yer almaz. Rapora yalnız sayı yazılır.
publish_enabled=false kalır; yayın kararı site deposundaki insan birleştirmesidir.
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.error
import urllib.request

from app import panel_rbac, yazi_suzgeci
from app.comparison.draft import sentences

V2_KATMAN = "Raporlama ve görselleştirme"
SAHIP, DEPO = "mefistotales-cell", "tarimdapusula-brecete"
KOK = f"https://api.github.com/repos/{SAHIP}/{DEPO}"
DURUM = Path("/var/lib/agroengine-panel/yayin-koprusu.json")
EN_COK = 10  # bir çalışmada en çok istek
DAL = r"agroengine/oto_[0-9a-f]{20}"
_DOSYA = r"taslaklar/oto-[0-9a-f]{20}\.json"
_IZINLI = tuple((y, re.compile(d)) for y, d in (
    ("GET", rf"/pulls\?state=all&head={SAHIP}:{DAL}"), ("GET", r"/git/ref/heads/main"), ("POST", r"/git/refs"),
    ("GET", rf"/contents/{_DOSYA}\?ref={DAL}"), ("PUT", rf"/contents/{_DOSYA}"), ("POST", r"/pulls"), ("PATCH", r"/pulls/\d+")))
KAYNAK = re.compile(r"^\d+\. (.+?)\.? (https?://\S+)$")
_HARF = str.maketrans("çğıöşüâîûÇĞİIÖŞÜÂÎÛ", "cgiosuaiucgiiosuaiu")


class KopruHatasi(RuntimeError):
    pass


def yazi_kaydi(icerik: dict, tarih: str) -> dict:
    """Panel içeriği → sitenin yazı şeması (yayin/araclar/yazi-ekle.mjs). Metin değiştirilmez."""
    govde, _, kaynakca = str(icerik["summary"]).partition("\n\nKaynaklar\n")
    paragraf = [p.strip() for p in re.split(r"\n+", govde) if p.strip()]
    satirlar = [s.strip() for s in kaynakca.splitlines() if s.strip()]
    kaynaklar = [{"ad": m.group(1), "url": m.group(2)} for s in satirlar if (m := KAYNAK.match(s))]
    baslik = " ".join(str(icerik["title"]).split())
    if not baslik or not paragraf or not kaynaklar or len(kaynaklar) != len(satirlar):
        raise ValueError("başlık, metin ya da kaynakça eksik")
    ozet = ""
    for c in sentences(paragraf[0]):
        if ozet and len(ozet) + len(c) > 200:
            break
        ozet = f"{ozet} {c}".strip()
    slug = re.sub(r"[^a-z0-9]+", "-", baslik.translate(_HARF).lower()).strip("-")[:70].strip("-")
    return {"id": f"{tarih}-{slug}", "tur": "arastirma", "tarih": tarih, "yer": yazi_suzgeci.ulke_adi(icerik.get("country")) or yazi_suzgeci.ULUSLARARASI, "etiket": "Araştırma", "kategori": "arastirma",
            "baslik": baslik, "ozet": ozet, "govde": paragraf, "kaynaklar": kaynaklar}


def onaylananlar() -> tuple[list[dict], set[str]]:
    """(son durumu onay olan otomatik yazılar, panelde hâlâ onaylı ya da yayımlanmış kimlikler)."""
    with panel_rbac.rbac_db() as con:
        if not con.execute("SELECT 1 FROM sqlite_master WHERE name = 'otomatik_besleme'").fetchone():
            return [], set()
        satir = con.execute(
            "SELECT c.id, c.title, c.country, c.summary, c.status, (SELECT max(a.created_at) FROM audit_log a WHERE a.content_id = c.id "
            "AND a.action_type = 'content_approve') AS onay FROM contents c JOIN otomatik_besleme b ON b.icerik_id = c.id "
            "WHERE c.status IN ('onaylandi', 'yayimlandi') ORDER BY onay, c.id").fetchall()
    satir = [dict(s) for s in satir]
    return [s for s in satir if s["status"] == "onaylandi" and s["onay"]], {s["id"] for s in satir}


class GitHub:
    def __init__(self, anahtar: str, ac=urllib.request.urlopen):
        self.anahtar, self.ac = anahtar, ac

    def __call__(self, yontem: str, yol: str, govde: dict | None = None):
        if not any(yontem == y and d.fullmatch(yol) for y, d in _IZINLI):
            raise KopruHatasi(f"izin verilmeyen istek: {yontem} {yol.split('?')[0]}")
        if yontem == "POST" and yol == "/git/refs" and not re.fullmatch(f"refs/heads/{DAL}", govde["ref"]):
            raise KopruHatasi("izin verilmeyen dal")
        if yontem == "PUT" and not re.fullmatch(DAL, govde["branch"]):
            raise KopruHatasi("izin verilmeyen dal")
        if yontem == "POST" and yol == "/pulls" and govde.get("draft") is not True:
            raise KopruHatasi("yalnız taslak istek açılır")
        if yontem == "PATCH" and govde != {"state": "closed"}:
            raise KopruHatasi("istek yalnız kapatılabilir")
        r = urllib.request.Request(KOK + yol, method=yontem, data=json.dumps(govde).encode() if govde is not None else None, headers={
            "Authorization": f"Bearer {self.anahtar}", "Accept": "application/vnd.github+json", "User-Agent": "agroengine", "Content-Type": "application/json"})
        try:
            with self.ac(r, timeout=30) as y:
                return json.loads(y.read() or b"null")
        except urllib.error.HTTPError as h:  # yanıtın gövdesi ve anahtar hataya yazılmaz
            if h.code == 404 and yontem == "GET":
                return None
            raise KopruHatasi(f"GitHub HTTP {h.code}: {yontem} {yol.split('?')[0]}") from None
        except (urllib.error.URLError, TimeoutError) as h:
            raise KopruHatasi(f"GitHub'a ulaşılamadı: {type(h).__name__}") from None


def _govde(kayit: dict, dosya: str) -> str:
    return (f"Bu yazıyı editör panelde onayladı. Yapay zekâ desteğiyle, aşağıdaki kaynaklardan hazırlandı.\n\n**{kayit['baslik']}**\n\n{kayit['ozet']}\n\n"
            f"- Dosya: `{dosya}`\n- Kaynak sayısı: {len(kayit['kaynaklar'])}\n\n"
            "Son okuma site editöründedir. İstek taslak açılır ve kendiliğinden birleşmez.")


def _yaz(gh, kimlik: str, kayit: dict, dal: str, dosya: str) -> None:
    var = gh("GET", f"/contents/{dosya}?ref={dal}")
    metin = json.dumps({"yazilar": [kayit]}, ensure_ascii=False, indent=2) + "\n"
    gh("PUT", f"/contents/{dosya}", {"message": f"Taslak: {kayit['baslik']}"[:120], "content": base64.b64encode(metin.encode()).decode(), "branch": dal,
                                     **({"sha": var["sha"]} if var else {})})


def gonder(gh, icerik: dict, onceki: dict | None) -> dict:
    """Bir yazıyı taslak isteğe çevirir ya da açık taslağı günceller. Dönüş: durum dosyasına yazılacak kayıt."""
    kimlik = icerik["id"]
    tarih = (onceki or {}).get("tarih") or (datetime.now(timezone.utc) + timedelta(hours=3)).date().isoformat()
    kayit = yazi_kaydi(icerik, tarih)
    # Özet "yer" alanına bakmaz: alanın değişmesi, editörün sitede elle düzelttiği açık taslakları yeniden yazdırmasın (23 Aralık 2026).
    ozet = hashlib.sha256(json.dumps({**kayit, "yer": "Türkiye"}, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]
    dal, dosya = f"agroengine/{kimlik}", f"taslaklar/{kimlik.replace('_', '-')}.json"
    istekler = gh("GET", f"/pulls?state=all&head={SAHIP}:{dal}") or []
    if istekler:
        i = istekler[0]
        durum = "acik" if i["state"] == "open" else "birlesti" if i.get("merged_at") else "kapali"
        if durum == "acik" and (onceki or {}).get("ozet") != ozet:
            _yaz(gh, kimlik, kayit, dal, dosya)
        return {"istek": i["number"], "durum": durum, "ozet": ozet, "tarih": tarih}
    try:
        gh("POST", "/git/refs", {"ref": f"refs/heads/{dal}", "sha": gh("GET", "/git/ref/heads/main")["object"]["sha"]})
    except KopruHatasi as h:
        if "HTTP 422" not in str(h):  # 422: dal önceki yarım çalışmadan var; dosya yine yazılır
            raise
    _yaz(gh, kimlik, kayit, dal, dosya)
    i = gh("POST", "/pulls", {"title": kayit["baslik"][:200], "head": dal, "base": "main", "draft": True, "body": _govde(kayit, dosya)})
    return {"istek": i["number"], "durum": "acik", "ozet": ozet, "tarih": tarih}


def calistir(durum_yolu=DURUM, ortam=None, gh=None) -> dict:
    ortam = os.environ if ortam is None else ortam
    yazilar, onayli = onaylananlar()
    yol = Path(durum_yolu)
    durum = json.loads(yol.read_text(encoding="utf-8")) if yol.is_file() else {}
    bekleyen = [y for y in yazilar if y["id"] not in durum]
    rapor = {"acik": False, "onayli": len(yazilar), "bekleyen": len(bekleyen), "gonderilen": 0, "guncellenen": 0, "kapatilan": 0, "eksik": 0, "hata": 0,
             "publish_enabled": False}
    anahtar = (ortam.get("SITE_TASLAK_TOKEN") or "").strip()
    if ortam.get("PUBLISH_BRIDGE") != "on" or not (anahtar or gh):
        return rapor
    rapor["acik"], gh = True, gh or GitHub(anahtar)

    def kaydet():
        gecici = yol.with_suffix(".tmp")
        gecici.write_text(json.dumps(durum, ensure_ascii=False, indent=1), encoding="utf-8")
        gecici.replace(yol)

    def dene(is_):
        try:
            return is_()
        except KopruHatasi as h:
            print(f"::warning::yayın köprüsü: {h}")
            rapor["hata"] += 1

    for kimlik, d in durum.items():  # onayı geri alınan yazı
        if d["durum"] == "acik" and kimlik not in onayli and dene(lambda: gh("PATCH", f"/pulls/{d['istek']}", {"state": "closed"})):
            d["durum"] = "kapali"
            rapor["kapatilan"] += 1
            kaydet()
    acik = [y for y in yazilar if durum.get(y["id"], {}).get("durum") == "acik"]
    for y in [*bekleyen[:EN_COK], *acik]:
        if rapor["hata"] >= 3:
            break  # anahtar ya da ağ bozuk: ısrar edilmez
        once = durum.get(y["id"])
        try:
            yeni = dene(lambda: gonder(gh, y, once))
        except ValueError:
            rapor["eksik"] += 1
            continue
        if yeni:
            rapor["gonderilen"] += once is None
            rapor["guncellenen"] += once is not None and once["ozet"] != yeni["ozet"]
            durum[y["id"]] = yeni
            kaydet()
    rapor["bekleyen"] = sum(y["id"] not in durum for y in yazilar)
    return rapor


def main():
    r = calistir()
    print("YAYIN_KOPRUSU " + json.dumps(r, ensure_ascii=False))
    return r


if __name__ == "__main__":
    raise SystemExit(1 if main()["hata"] else 0)
