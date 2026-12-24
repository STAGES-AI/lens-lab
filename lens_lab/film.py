# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Parametric scene-linear film response with separate photochemical texture and LUT export."""
from pathlib import Path
import bpy
from bpy_extras.io_utils import ExportHelper
from .nodes import Graph,append_group,stack,controls
from .stocks import SOURCES,FIELDS,STOCKS,CATEGORIES,ITEMS,MATRICES,response

LIMITS=((.45,1.8),(0,2),(-.4,.4),(-.3,.3),(0,.6),(0,.025),(0,.15),(0,.3))

def film_group(row):
    g=Graph(row[0])
    mix=g.knob('Mix',1)
    exposure=g.knob('Exposure',0,-4,4)
    gamma,sat,warm,tint,k,lift,grain,halo=[g.knob(name,v,*bounds) for name,v,bounds in zip(FIELDS,row[3:-1],LIMITS)]
    grain_size=g.knob('Grain size',1,.4,5)
    glowsize=g.knob('Glow per 1K',4.2,.25,24)
    threshold=g.knob('Glow threshold',.9,.1,10)
    op=g.calc
    mul=g.product
    add=g.sum
    def alpha(src,mode):
        n=g.add('CompositorNodePremulKey',mode)
        g.plug(src,n.inputs[0])
        n.inputs['Type'].default_value=mode
        return n.outputs[0]
    clean=alpha(g.src,'To Straight')
    split=g.add('CompositorNodeSeparateColor','Linear RGB')
    g.plug(clean,split.inputs[0])
    original=list(split.outputs)[:3]
    def dot(values,weights):
        return add(*(mul(a,b) for a,b in zip(values,weights) if b!=0))
    matrix=MATRICES[row[-1]]
    channels=original if row[-1]=='color' else [dot(original,r) for r in matrix]
    y=dot(channels,(.2126,.7152,.0722))
    exp=op('POWER',2.,exposure)
    gain=(add(1,warm),op('SUBTRACT',1,tint),op('SUBTRACT',1,warm))
    norm=add(1,mul(.18,k))
    # Red-edge bleed responds to bright regions only. Neutral glow for monochrome.
    hot=op('MAXIMUM',0,op('SUBTRACT',dot(original,(.2126,.7152,.0722)),threshold))
    glow=g.blur(hot,g.scaled(glowsize))
    luma=g.add('CompositorNodeRGBToBW','Diffuse spill')
    g.plug(glow,luma.inputs[0])
    glow=mul(op('MAXIMUM',op('SUBTRACT',luma.outputs[0],hot),0),halo)
    spill=(1,.22,.07) if row[-1] in ('color','purple','cyan','redscale') else (1,1,1)
    # Noise is seeded by scene frame and image pixel, so retries are deterministic.
    coords=g.coords()
    scaled=g.add('ShaderNodeVectorMath','Grain size')
    scaled.operation='SCALE'
    g.plug(coords['Pixel'],scaled.inputs[0])
    g.plug(op('DIVIDE',1,grain_size),scaled.inputs['Scale'])
    cell=g.add('ShaderNodeVectorMath','Grain cell')
    cell.operation='FLOOR'
    g.plug(scaled.outputs[0],cell.inputs[0])
    clock=g.add('CompositorNodeSceneTime','Frame')
    noise=g.add('ShaderNodeTexWhiteNoise','Emulsion')
    noise.noise_dimensions='4D'
    g.plug(cell.outputs[0],noise.inputs['Vector'])
    g.plug(clock.outputs['Frame'],noise.inputs['W'])
    value=op('MAXIMUM',mul(y,exp),0)
    envelope=op('DIVIDE',op('SQRT',value,0),add(1,value))
    texture=mul(grain,op('SUBTRACT',noise.outputs[0],.5),envelope)
    combine=g.add('CompositorNodeCombineColor','Linear positive')
    for i,x in enumerate(channels):
        color=add(y,mul(op('SUBTRACT',x,y),sat))
        a=op('MAXIMUM',mul(color,gain[i],exp,1/.18),0)
        p=mul(.18,op('POWER',a,gamma))
        q=add(op('DIVIDE',mul(p,norm),add(1,mul(p,k))),lift)
        finish=add(q,texture,mul(spill[i],glow))
        g.plug(finish,combine.inputs[i])
    g.plug(split.outputs['Alpha'],combine.inputs['Alpha'])
    return g.finish(g.mix(g.src,alpha(combine.outputs[0],'To Premultiplied'),mix))


def items(s,context):
    return ITEMS.get(s.ll_stock_family,ITEMS[CATEGORIES[0][0]])
def switch(s,context):
    s.ll_stock=items(s,context)[0][0]


class LL_OT_Stock(bpy.types.Operator):
    bl_idname='lens_lab.stock'
    bl_label='Apply stock'
    bl_description='Add one scene look at the compositor output or replace its current response. Reference ratings are informational'
    bl_options={'UNDO'}

    def execute(self,context):
        s=context.scene
        key=s.ll_stock
        row=STOCKS[key]
        kind='print' if s.ll_stock_family=='Print' else 'stock'
        prev=next((n for n in stack(s) if n.get('ll_kind')==kind),None)
        if prev:
            t=prev.id_data
            if t.library or t.users>1+int(t.use_fake_user):
                self.report({'ERROR'},'Use a local single-user compositor for this scene first')
                return {'CANCELLED'}
            if any(i.is_linked for i in list(prev.inputs)[1:]):
                self.report({'ERROR'},'Preserve hand-wired inputs by changing this group in the node editor')
                return {'CANCELLED'}
            sub=prev.node_tree
            prev.node_tree=film_group(row)
            prev.mute=False
            prev.label='LL • '+row[0]
            prev['ll_source']=SOURCES[row[2]]
            for i in list(prev.inputs)[1:]:
                i.default_value=next(v.default_value for v in prev.node_tree.interface.items_tree if v.identifier==i.identifier)
            if sub.users==0:
                bpy.data.node_groups.remove(sub)
            n=prev
        else:
            try:
                n=append_group(context,lambda:film_group(row),row[0],kind,SOURCES[row[2]])
            except ValueError as exc:
                self.report({'ERROR'},str(exc))
                return {'CANCELLED'}
        n['ll_stock']=row[0]
        n['ll_response']=row[-1]
        n.show_options=True
        return {'FINISHED'}


def lut_params(scene):
    return [({i.name:i.default_value for i in list(n.inputs)[1:]},n['ll_response']) for n in stack(scene)
            if n.get('ll_kind') in ('stock','print') and not n.mute]


def write_cube(path,params,size=33):
    with open(path,'w',encoding='utf-8') as f:
        f.write('# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027\n# STAGES Lens Lab | linear Rec.709 RGB in / out | tone and color only\n')
        f.write(f'LUT_3D_SIZE {size}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        for b in range(size):
            for g in range(size):
                for r in range(size):
                    values=[r/(size-1),g/(size-1),b/(size-1)]
                    for settings,kind in params:
                        values=response(values,settings,kind)
                    f.write('%.8f %.8f %.8f\n'%tuple(values))


class LL_OT_Lut(bpy.types.Operator,ExportHelper):
    bl_idname='lens_lab.lut'
    bl_label='Export stock LUT'
    bl_description='Export current stock and print tone and color for a 0–1 linear Rec.709 input. Excludes spatial effects'
    filename_ext='.cube'
    filter_glob:bpy.props.StringProperty(default='*.cube',options={'HIDDEN'})
    size:bpy.props.EnumProperty(name='Lattice',items=[('33','33³','Standard'),('65','65³','Fine')])

    def execute(self,context):
        params=lut_params(context.scene)
        if not params:
            self.report({'WARNING'},'Enable a stock or print look first')
            return {'CANCELLED'}
        try:
            write_cube(Path(bpy.path.abspath(self.filepath)),params,int(self.size))
        except OSError as exc:
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}
        return {'FINISHED'}


def draw(l,s):
    col=l.column(align=True)
    col.prop(s,'ll_stock_family',text='')
    col.prop(s,'ll_stock',text='')
    r=STOCKS.get(s.ll_stock)
    if not r:
        return
    row=l.row(align=True)
    row.label(text=r[1])
    row.operator('wm.url_open',text='Source',icon='URL').url=SOURCES[r[2]]
    l.label(text='Simulated  /  Linear Rec.709')
    layers=[n for n in stack(s) if n.get('ll_kind') in ('stock','print')]
    kind='print' if s.ll_stock_family=='Print' else 'stock'
    exists=any(n.get('ll_kind')==kind for n in layers)
    l.operator('lens_lab.stock',text=('Replace ' if exists else 'Apply ')+kind,icon='NODE_COMPOSITING')
    for n in layers:
        controls(l,n)
    if layers:
        l.operator('lens_lab.lut',text='Export color LUT',icon='EXPORT')
        if not s.render.use_compositing:
            l.prop(s.render,'use_compositing',text='Enable compositing')
