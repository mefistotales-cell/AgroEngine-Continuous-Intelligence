import pytest
from app.workflow import ingest,records,transition,audit
@pytest.fixture
def sample(tmp_path,monkeypatch):
    monkeypatch.setenv('WORKFLOW_DB',str(tmp_path/'db.sqlite'))
    return dict(title='Örnek pazar',url='https://example.org/a',category='Tarım',region='ABD',published='2020-01-01',summary='Özgün özet')
def test_dedup(sample):
    assert ingest(sample)==ingest(sample); assert len(records())==1; assert len(audit())==1
def test_review(sample):
    r=ingest(sample); transition(r['id'],'review'); assert transition(r['id'],'approve','Editör kontrolü',['https://example.org/a','https://example.net/b'])['status']=='approved'
def test_gate(sample):
    r=ingest(sample)
    with pytest.raises(ValueError): transition(r['id'],'approve')
    transition(r['id'],'review')
    with pytest.raises(ValueError): transition(r['id'],'approve','not',['https://example.org/a','https://example.org/b'])
def test_demo(sample):
    r=ingest(dict(sample,demo=True)); transition(r['id'],'review')
    with pytest.raises(ValueError): transition(r['id'],'approve','not',['https://example.org/a','https://example.net/b'])
def test_revise(sample):
    r=ingest(sample); transition(r['id'],'review'); transition(r['id'],'reject'); assert transition(r['id'],'revise')['status']=='draft'
