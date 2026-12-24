# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Create the Blender extension ZIP from authored source and distribution notices."""
from pathlib import Path
import tomllib
import zipfile
ROOT=Path(__file__).resolve().parent
EXT=ROOT/'lens_lab'
def build():
    manifest=tomllib.loads((EXT/'blender_manifest.toml').read_text(encoding='utf-8'))
    target=ROOT/(manifest['id']+'-'+manifest['version']+'.zip')
    with zipfile.ZipFile(target,'w') as archive:
        files=[p for p in EXT.iterdir() if p.is_file() and p.suffix in ('.py','.toml','.json')]
        for src in sorted(files+[ROOT/k for k in ('LICENSE','CONTRIBUTING.md','RESEARCH.md','MANUAL.md')]):
            # The offline guide occupies the README slot inside the extension.
            info=zipfile.ZipInfo('README.md' if src.name=='MANUAL.md' else src.name)
            info.external_attr=0o100644<<16
            data=src.read_bytes()
            if src.suffix=='.md':
                data=data.replace(b'](lens_lab/',b'](')
            archive.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return target
if __name__=='__main__':
    print(build().name)
