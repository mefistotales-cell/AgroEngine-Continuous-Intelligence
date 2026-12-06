import json,sys
from pathlib import Path
from app.core import normalize
from app.store import save
if __name__=='__main__':
    if sys.argv[1:]!=['demo']: raise SystemExit('Kullanım: python -m app.cli demo')
    item=normalize(json.loads((Path(__file__).resolve().parents[1]/'examples/demo.json').read_text()))
    save(item); print(json.dumps(item,ensure_ascii=False,indent=2))
