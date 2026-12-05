"""Build a self-contained offline HTML from executed solver presets and G5 evidence."""
import json
from pathlib import Path
from engine import build_bundle
HERE=Path(__file__).resolve().parent
if __name__=='__main__':
    bundle=build_bundle();text=json.dumps(bundle,separators=(',',':'),allow_nan=False).replace('</','<\\/')
    (HERE/'bundle.json').write_text(text,encoding='utf-8')
    (HERE/'ZAD_Research_Demo.html').write_text((HERE/'template.html').read_text(encoding='utf-8').replace('/*__BUNDLE__*/',text),encoding='utf-8')
    print('Built standalone HTML',flush=True)
