# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
from pxr import Usd,UsdGeom
from pathlib import Path
import sys,json,math
path=Path(sys.argv[1])
cfg=json.loads(path.with_suffix('.json').read_text())
stage=Usd.Stage.Open(str(path.with_suffix('.usda')))
cam=UsdGeom.Camera(stage.GetDefaultPrim())
assert cam and UsdGeom.GetStageUpAxis(stage)=='Y' and UsdGeom.GetStageMetersPerUnit(stage)==1.0
assert stage.GetTimeCodesPerSecond()==cfg['fps']
assert cam.GetFocalLengthAttr().GetNumTimeSamples()==len(cfg['frames'])
for st in cfg['frames']:
    t=st['frame']
    c=cam.GetCamera(t)
    assert abs(c.focalLength*100-st['focal_mm'])<.00005
    assert abs(c.focusDistance-st['focus_m'])<.00005
    for j,(k,sign) in enumerate(((0,1),(2,1),(1,-1),(3,1))):
        for i in range(4):
            assert abs(c.transform[i][j]-sign*st['world_m'][k][i])<.00005
    for i,a in enumerate((c.horizontalAperture,c.verticalAperture)):
        assert abs(a*100-st['aperture_mm'][i])<.00005
    for i,a in enumerate((c.horizontalApertureOffset,c.verticalApertureOffset)):
        assert abs(a*100-st['offset_mm'][i])<.00005
print('OpenUSD',Usd.GetVersion(),'read back all',len(cfg['frames']),'camera matrices, focal lengths, gates, shifts and focus distances')
