# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Editable optical effects. Use independent layers with actual native controls and bypass."""
from math import radians
import bpy
from .nodes import Graph,append_group,stack,controls
from .stocks import SOURCES

# These are visual starting points, never manufacturer filter matches.
FX={
    'Diffusion':[
        ('Black mist','black','mist',(.18,3.6,.8,(1,.96,.91))),
        ('Pearl veil','black','mist',(.3,9,.35,(1,.99,.94))),
        ('Warm diffusion','black','mist',(.27,6,.6,(1,.68,.42))),
        ('Cool diffusion','black','mist',(.22,5,.65,(.51,.78,1))),
        ('Soft focus','filter','soft',(.31,2.4,2.4)),
        ('Horizontal smear','streak','soft',(.28,10,.4)),
        ('Vertical smear','filter','soft',(.22,.45,7)),
        ('Red halation','cineglow','mist',(.26,5.5,1.1,(1,.17,.045)))],
    'Light & reflections':[
        ('Bloom','glare','glare',('Bloom',.14,1)),
        ('Fog glow','glare','glare',('Fog Glow',.24,.92)),
        ('Lens ghosts','glare','glare',('Ghosts',.17,1.45)),
        ('Simple star','glare','glare',('Simple Star',.105,1.4)),
        ('Radial sunbeams','glare','glare',('Sun Beams',.085,1.1))],
    'Streak & star':[
        ('Blue streak','streak','rays',(2,0,(.26,.52,1))),
        ('Amber streak','streak','rays',(2,0,(1,.49,.16))),
        ('Silver streak','streak','rays',(2,0,(1,1,1))),
        ('Vertical streak','streak','rays',(2,90,(.8,.88,1))),
        ('Four-point star','stars','rays',(4,45,(1,.91,.8))),
        ('Six-point star','stars','rays',(6,0,(1,.95,.9))),
        ('Eight-point star','stars','rays',(8,22.5,(1,1,1))),
        ('Twelve-point star','stars','rays',(12,15,(1,.98,.93)))],
    'Field & aberration':[
        ('Barrel distortion','dispersion','radial',(.055,0)),
        ('Pincushion distortion','dispersion','radial',(-.048,0)),
        ('Radial color fringe','dispersion','radial',(0,.012)),
        ('Horizontal color split','dispersion','split',(0,.014)),
        ('Vintage distortion','dispersion','radial',(.023,.01)),
        ('Natural vignetting','filter','shade',(.18,.15,.65)),
        ('Wide open corners','filter','shade',(.46,.23,.68)),
        ('Light center grad','filter','shade',(.22,0,.58)),
        ('Reverse vignette','filter','shade',(-.18,.25,.65)),
        ('Edge astigmatism','filter','astig',(.5,.18,.66))],
    'Aperture studies':[
        ('Round bokeh','glare','bokeh',(8,1,0,0)),
        ('Triangular bokeh','glare','bokeh',(3,.03,0,0)),
        ('Pentagonal bokeh','glare','bokeh',(5,.08,0,0)),
        ('Hexagonal bokeh','glare','bokeh',(6,.05,0,0)),
        ('Octagonal bokeh','glare','bokeh',(8,.10,0,0)),
        ('Mirror lens rings','glare','bokeh',(8,1,.6,0)),
        ('Spectral bokeh','glare','bokeh',(9,.4,.08,.38))],
    'Motion & detail':[
        ('Zoom trail','filter','path',(1.06,0,0,0)),
        ('Rotational trail','filter','path',(1,2,0,0)),
        ('Directional drag','filter','path',(1,0,.012,12)),
        ('Spiral trail','filter','path',(1.035,1.8,0,0)),
        ('Low-pass softness','filter','kernel',('Soften',.24)),
        ('Local sharpness','filter','kernel',('Diamond Sharpen',.095)),
        ('Microcontrast','filter','kernel',('Box Sharpen',.04))],
}
ALL={str(i):row for i,row in enumerate(x for arr in FX.values() for x in arr)}
CATEGORIES=[(k,k,k) for k in FX]
ITEMS={k:[(i,v[0],'Add '+v[0],int(i)) for i,v in ALL.items() if v in group] for k,group in FX.items()}
def items(s,context):
    return ITEMS.get(s.ll_fx_family,ITEMS[CATEGORIES[0][0]])
def switch(s,context):
    s.ll_fx=items(s,context)[0][0]

def effect_group(row):
    name,source,kind,params=row
    g=Graph(name)
    p=g.plug
    knob=g.knob
    src=g.src

    def node(tp):
        n=g.add('CompositorNode'+tp,name)
        p(src,n.inputs[0])
        return n

    def wire(n,k,v,a=0,b=1,mode='Float',label=None):
        p(knob(label or k,v,a,b,mode),n.inputs[k])

    def pair_blur(x,y):
        vec=g.add('ShaderNodeCombineXYZ','Anisotropic width')
        p(g.scaled(knob('Width / 1K',x,0,40)),vec.inputs['X'])
        p(g.scaled(knob('Height / 1K',y,0,40)),vec.inputs['Y'])
        return g.blur(src,vec.outputs[0])

    if kind=='mist':
        mix,size,threshold,tint=params
        level=knob('Amount',mix)
        gate=knob('Threshold',threshold,0,8)
        lum=node('RGBToBW').outputs[0]
        fraction=g.calc('DIVIDE',g.calc('MAXIMUM',0,g.calc('SUBTRACT',lum,gate)),g.calc('MAXIMUM',.0001,lum))
        bright=g.mix(src,fraction,1,'MULTIPLY')
        halo=g.blur(bright,g.scaled(knob('Radius / 1K',size,.1,40)))
        halo=g.mix(halo,knob('Tint',(*tint,1),kind='Color'),1,'MULTIPLY')
        out=g.mix(src,halo,level,'ADD')
    elif kind=='soft':
        out=g.mix(src,pair_blur(*params[1:]),knob('Amount',params[0]))
    elif kind in ('glare','rays'):
        tp,strength,threshold=params if kind=='glare' else ('Streaks',.27,1.35)
        n=node('Glare')
        n.inputs['Type'].default_value=tp
        n.inputs['Quality'].default_value='High'
        wire(n,'Strength',strength,0,2)
        wire(n,'Threshold',threshold,0,12)
        wire(n,'Smoothness',.23)
        if tp in ('Bloom','Fog Glow'):
            wire(n,'Size',.34)
        if tp in ('Streaks','Ghosts','Simple Star'):
            wire(n,'Iterations',4,2,5,'Int')
        if tp in ('Streaks','Simple Star'):
            wire(n,'Fade',.87,.7,1)
        if tp in ('Streaks','Ghosts'):
            wire(n,'Color Modulation',.1)
        if tp=='Streaks':
            wire(n,'Streaks',params[0],2,16,'Int','Rays')
            p(g.product(knob('Angle °',params[1],-180,180),radians(1)),n.inputs['Streaks Angle'])
        if tp=='Sun Beams':
            pos=g.add('ShaderNodeCombineXYZ','Source UV')
            p(knob('Sun X',.5),pos.inputs[0])
            p(knob('Sun Y',.67),pos.inputs[1])
            p(pos.outputs[0],n.inputs['Sun Position'])
            wire(n,'Size',.16)
        tint=params[2] if tp=='Streaks' else (1,1,1)
        wire(n,'Tint',(*tint,1),mode='Color')
        out=n.outputs['Image']
    elif kind in ('radial','split'):
        n=node('Lensdist')
        n.inputs['Type'].default_value='Radial' if kind=='radial' else 'Horizontal'
        if kind=='radial':
            wire(n,'Distortion',params[0],-.35,.35)
        wire(n,'Dispersion',params[1],0,.2)
        n.inputs['Fit'].default_value=False
        n.inputs['Jitter'].default_value=False
        out=n.outputs[0]
    elif kind in ('shade','astig'):
        ramp=g.add('ShaderNodeMapRange','Radial blend')
        ramp.interpolation_type='SMOOTHSTEP'
        p(g.center(),ramp.inputs[0])
        wire(ramp,'From Min',params[1],0,.48,label='Clear radius')
        wire(ramp,'From Max',params[2],.5,.75,label='Falloff end')
        amount=g.product(ramp.outputs[0],knob('Amount',params[0],-1 if kind=='shade' else 0,1))
        if kind=='shade':
            out=g.mix(src,(0.,0.,0.,1.),amount)
        else:
            out=g.mix(src,pair_blur(4,.8),amount)
    elif kind=='bokeh':
        n=node('BokehBlur')
        iris=g.add('CompositorNodeBokehImage','Aperture shape')
        wire(iris,'Flaps',params[0],3,24,'Int','Blades')
        p(g.product(knob('Angle °',0,-180,180),radians(1)),iris.inputs['Angle'])
        wire(iris,'Roundness',params[1],-1,1)
        wire(iris,'Catadioptric Size',params[2],0,.95,label='Ring')
        wire(iris,'Color Shift',params[3])
        p(iris.outputs[0],n.inputs['Bokeh'])
        p(g.calc('MAXIMUM',1,g.scaled(knob('Radius / 1K',8.,.2,40))),n.inputs['Size'])
        out=g.mix(src,n.outputs[0],knob('Mix',.22))
    elif kind=='path':
        n=node('DBlur')
        n.inputs['Samples'].default_value=5
        wire(n,'Scale',params[0],.75,1.25)
        wire(n,'Amount',params[2],0,.2)
        for k,v in [('Rotation',params[1]),('Direction',params[3])]:
            p(g.product(knob(k+' °',v,-180,180),radians(1)),n.inputs[k])
        out=g.mix(src,n.outputs[0],knob('Mix',.32))
    elif kind=='kernel':
        n=node('Filter')
        n.inputs['Type'].default_value=params[0]
        wire(n,'Factor',params[1])
        out=n.outputs[0]
    else:
        raise ValueError(kind)
    return g.finish(out)

class LL_OT_Fx(bpy.types.Operator):
    bl_idname='lens_lab.fx'
    bl_label='Add optical effect'
    bl_description='Append a new adjustable optical layer at the end of this scene’s compositor'
    bl_options={'UNDO'}

    def execute(self,context):
        row=ALL[context.scene.ll_fx]
        try:
            n=append_group(context,lambda:effect_group(row),row[0],'fx',SOURCES[row[1]])
        except ValueError as e:
            self.report({'ERROR'},str(e))
            return {'CANCELLED'}
        n['ll_fx']=row[0]
        n.show_options=True
        return {'FINISHED'}

def draw(l,s):
    col=l.column(align=True)
    col.prop(s,'ll_fx_family',text='')
    col.prop(s,'ll_fx',text='')
    row=ALL.get(s.ll_fx)
    if not row:
        return
    if row[2] in ('radial','split','path'):
        l.label(text='Check edges for displacement',icon='INFO')
    if row[2]=='bokeh':
        l.label(text='Full-image blur, no depth',icon='INFO')
    line=l.row(align=True)
    line.operator('lens_lab.fx',text='Add effect',icon='ADD')
    line.operator('wm.url_open',text='Reference',icon='URL').url=SOURCES[row[1]]
    for n in stack(s):
        if n.get('ll_kind')=='fx':
            controls(l,n)
    if not s.render.use_compositing:
        l.prop(s.render,'use_compositing',text='Enable compositing')
