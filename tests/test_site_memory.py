import unittest,tempfile,json,sqlite3
from pathlib import Path
from app.site_memory import inspect,archive,canonical
class SiteMemory(unittest.TestCase):
 def setUp(self):
  self.row={'id':'eski','kategori':'teknoloji','tarih':'2026-09-01','baslik':'Süt üretiminde hassas yemleme teknolojisi','kaynaklar':[{'url':'https://example.org/a'}]}
 def test_duplicate(self):
  self.assertEqual(inspect(dict(self.row,id='yeni'),[self.row])['status'],'review_duplicate')
 def test_related(self):
  x=dict(self.row,id='yeni',baslik='Süt üretiminde enerji ekonomisi',kaynaklar=[])
  self.assertEqual(inspect(x,[self.row])['related'][0]['id'],'eski')
 def test_category(self):
  with self.assertRaises(ValueError): inspect(dict(self.row,kategori='yeni-kategori'),[])
 def test_url(self):
  self.assertEqual(canonical('https://example.org/a?utm_source=x'),canonical('https://example.org/a'))
 def test_archive_versions(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'site.json'; db=Path(d)/'db'; p.write_text(json.dumps({'yazilar':[self.row]})); archive(p,db); archive(p,db)
   p.write_text(json.dumps({'yazilar':[dict(self.row,baslik='Yeni sürüm')]})); archive(p,db)
   with sqlite3.connect(db) as c: self.assertEqual(c.execute('select count(*) from site_versions').fetchone()[0],2)
