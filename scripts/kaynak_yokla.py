"""Geçici ölçüm 5: birleşecek kodun ilk okuması gerçek ağda; geçici arşivde kaydeder ve çapraz doğrular."""
import sys,json,time,tempfile,pathlib,collections
sys.path.insert(0,"kod")
from app import open_data as od, cross_verify as cv
db=pathlib.Path(tempfile.mkdtemp())/"a.duckdb"; b=time.time()
rep=od.collect("ticaret",db); print("OLC süre",round(time.time()-b),rep["status"],len(rep["records"]),rep["note"]); print("OLC",od.persist(rep,db))
with od.open_archive_db(str(db),read_only=True) as c: g=cv.collect(c)
s=cv.verify(g); print("OLC",dict(collections.Counter(x["status"] for x in s)))
for x in s: print("OLC",x["subject"],x["region"],x["period"],x["status"],x["spread_pct"],x["value"])
