from app.policy import compare, scenario, build
import pytest

def obs(region,value): return dict(region=region,value=value,metric='süt maliyeti',unit='TL/L',period='demo',method='aynı model',source='https://example.org/data')
def test_compare(): assert compare(obs('ABD',20),obs('Türkiye',25))['percent_difference']=='25.00'
def test_mismatch():
    b=obs('Türkiye',25); b['unit']='USD/L'; assert compare(obs('ABD',20),b)['status']=='incomparable'
def test_scenario(): assert scenario(30,60,10)['net_saving']=='1.8'
def test_bad():
    with pytest.raises(ValueError): scenario(30,101,10)
def test_missing():
    result=build(dict(id='x',title='Demo',category='Hayvancılık',url='https://example.org'))
    assert not result['publish_enabled'] and len(result['engines'])==13 and len(result['missing'])==4
