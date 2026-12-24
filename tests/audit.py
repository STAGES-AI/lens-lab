# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit a built extension offline. No network calls or external art dependencies."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tomllib
import zipfile

ROOT=Path(__file__).resolve().parents[1]
EXT=ROOT/'lens_lab'
data=json.loads((EXT/'library.json').read_text(encoding='utf8'))
info=tomllib.loads((EXT/'blender_manifest.toml').read_text(encoding='utf8'))
package=ROOT/(info['id']+'-'+info['version']+'.zip')
credit=data['credit']
assert 'NAKID™ PICTURES, LLC' in credit and 'Dustin Hollywood' in credit and 'STAGES AI, LLC' in credit and '2027' in credit
def audit(name,b):
    text=b.decode('utf8')
    if name!='LICENSE':
        assert credit in text,name
    assert not re.search(r'NAK' + r'ID(?!™)',text),name
    assert not re.search(r'/(?:Use' + r'rs|Volu' + r'mes|pri' + r'vate/tmp)/',text),name
with zipfile.ZipFile(package) as archive:
    packed=archive.namelist()
    expected={p.name for p in EXT.iterdir() if p.is_file() and p.suffix in {'.toml','.json','.py'}}
    expected.update({'README.md','RESEARCH.md','CONTRIBUTING.md','LICENSE'})
    assert len(packed)==len(expected) and set(packed)==expected, packed
    for item in packed:
        assert Path(item).name==item and not item.startswith('.')
        assert Path(item).suffix in ('.toml','.json','.py','.md') or item=='LICENSE'
        contents=archive.read(item)
        audit(item,contents)
        src=EXT/item
        if src.exists():
            assert src.read_bytes()==contents
        else:
            source=ROOT/('MANUAL.md' if item=='README.md' else item)
            assert source.read_bytes().replace(b'](lens_lab/',b'](')==contents
for path in [ROOT/'build.py',*sorted((ROOT/'tests').glob('*.py'))]:
    if path.name not in ('panel.py','inspect_api.py'):
        audit(path.name,path.read_bytes())
lenses=data['lenses']
rows=[r for family in lenses.values() for r in family['data']]
assert (len(rows),len(lenses),len(data['gates']))==(425, 46, 69)
assert (sum(bool(r[2]) for r in rows),sum(len(r)>3 for r in rows))==(410, 15)
for entry in lenses.values():
    assert entry['source'].startswith('https://')
    assert len({r[0] for r in entry['data']})==len(entry['data'])
    assert all(row[0]>0 and row[1]>0 and (len(row)==3 or row[3]>row[0]) for row in entry['data'])
for gate in data['gates'].values():
    assert gate[3].startswith('https://')
spec=importlib.util.spec_from_file_location('stocks',EXT/'stocks.py')
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
assert len(m.STOCKS)==147
assert len(set(r[0] for r in m.STOCKS.values()))==147
for value in m.STOCKS.values():
    assert m.SOURCES[value[2]].startswith('https://')
    assert value[-1] in m.MATRICES
# Blender stores enum positions. Keep the 1.1 kit, sensor and film IDs in order.
def catalog_signature(seq):
    return hashlib.sha256(json.dumps(seq,ensure_ascii=True,separators=(',',':')).encode()).hexdigest()
assert catalog_signature(list(lenses)[:27])=='19926b89d0c58cb1a6dfbae4b7da54cc7e9e0a67e36af32e105b37d2b4abdd67'
assert catalog_signature(list(data['gates'])[:10])=='4c317c13f3d82a33db4141c9ab51f68faf3a440f1ab0179376be0821e7d0b8fb'
assert catalog_signature([row[0] for row in list(m.STOCKS.values())[:81]])=='77bbda0fe2e8b7c07c1f54f543d8817bf09a3b6138572ee06f1bcea60301e80b'
print('Source match and attribution:',len(packed),'ZIP members. Verified reference keys and library totals.')
