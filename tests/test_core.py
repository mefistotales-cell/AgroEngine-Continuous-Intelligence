import unittest,json
from pathlib import Path
from app.core import normalize,score,CONFIG
class CoreTests(unittest.TestCase):
    def setUp(self): self.item=json.loads((Path(__file__).resolve().parents[1]/'examples/demo.json').read_text())
    def test_draft(self): self.assertEqual(normalize(self.item)['status'],'draft')
    def test_demo(self): self.assertTrue(normalize(self.item)['demo'])
    def test_duplicate_id(self): self.assertEqual(normalize(self.item)['id'],normalize(self.item)['id'])
    def test_bad_url(self):
        self.item['url']='file:///tmp/test'; self.assertRaises(ValueError,normalize,self.item)
    def test_bad_category(self):
        self.item['category']='other'; self.assertRaises(ValueError,normalize,self.item)
    def test_score(self): self.assertEqual(score({k:5 for k in CONFIG['weights']}),100)
    def test_invalid_score(self): self.assertRaises(ValueError,score,{'evidence':6})
    def test_future(self):
        self.item['published']='2999-01-01'; self.assertRaises(ValueError,normalize,self.item)
