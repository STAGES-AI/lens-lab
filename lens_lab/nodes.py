# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared Blender 5 compositor graph builder. Node group inputs are native, keyable sockets."""
from collections import defaultdict
import bpy
from .optics import socket,insert,local_tree

class Graph:
    def __init__(self, name):
        t=self.t=bpy.data.node_groups.new('LL • '+name,'CompositorNodeTree')
        for mode in ('INPUT','OUTPUT'):
            t.interface.new_socket(name='Image',in_out=mode,socket_type='NodeSocketColor')
        self.start=self.add('NodeGroupInput','Incoming')
        self.src=self.start.outputs[0]
        self.end=self.add('NodeGroupOutput','Output')

    def add(self,tp,title):
        n=self.t.nodes.new(tp)
        n.label=title
        n.width=174
        return n

    def plug(self,x,socket):
        if isinstance(x,bpy.types.NodeSocket):
            self.t.links.new(x,socket)
        else:
            socket.default_value=x

    def knob(self,name,default,lo=0.,hi=1.,kind='Float'):
        s=self.t.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocket'+kind)
        if kind not in ('Color','Vector'):
            s.min_value=lo
            s.max_value=hi
        s.default_value=default
        return self.start.outputs[name]

    def calc(self,op,a,b,title=''):
        n=self.add('ShaderNodeMath',title or op.title())
        n.operation=op
        self.plug(a,n.inputs[0])
        self.plug(b,n.inputs[1])
        return n.outputs[0]

    def product(self,*factors):
        x=factors[0]
        for y in factors[1:]:
            x=self.calc('MULTIPLY',x,y)
        return x

    def sum(self,*terms):
        x=terms[0]
        for y in terms[1:]:
            x=self.calc('ADD',x,y)
        return x

    def mix(self,a,b,weight,op='MIX'):
        n=self.add('ShaderNodeMix','Layer')
        n.data_type='RGBA'
        n.blend_type=op
        n.clamp_result=False
        n.clamp_factor=False
        self.plug(weight,socket(n,'Factor'))
        self.plug(a,socket(n,'A'))
        self.plug(b,socket(n,'B'))
        return socket(n,'Result',True)

    def blur(self,img,size):
        n=self.add('CompositorNodeBlur','Gaussian')
        self.plug(img,n.inputs[0])
        self.plug(size,n.inputs['Size'])
        return n.outputs[0]

    def scaled(self,size):
        n=self.add('CompositorNodeImageInfo','Resolution')
        self.plug(self.src,n.inputs[0])
        part=self.add('ShaderNodeSeparateXYZ','Width')
        self.plug(n.outputs['Dimensions'],part.inputs[0])
        return self.product(part.outputs[0],.001,size)

    def coords(self):
        n=self.add('CompositorNodeImageCoordinates','Coordinates')
        self.plug(self.src,n.inputs[0])
        return n.outputs

    def center(self):
        n=self.add('ShaderNodeVectorMath','Radius')
        n.operation='DISTANCE'
        self.plug(self.coords()['Normalized'],n.inputs[0])
        self.plug((.5,.5,0),n.inputs[1])
        return n.outputs['Value']

    def finish(self,img):
        self.plug(img,self.end.inputs[0])
        # Topological layout keeps each editable graph readable in the compositor.
        edges=defaultdict(list)
        for link in self.t.links:
            edges[link.to_node].append(link.from_node)
        levels={}
        def level(n):
            if n not in levels:
                levels[n]=max([level(src) for src in edges[n]] or [-1])+1
            return levels[n]
        stack=defaultdict(int)
        for n in self.t.nodes:
            k=level(n)
            n.location=(k*238,-stack[k])
            stack[k]+=max(245,110+26*len(n.inputs))
        return self.t


def stack(s):
    """Return groups in actual output order, walking the final image chain."""
    t=s.compositing_node_group
    if not t:
        return []
    n=next((n for n in t.nodes if n.type=='GROUP_OUTPUT' and n.is_active_output),None)
    found=[]
    visited=set()
    while n and n not in visited and n.inputs and n.inputs[0].is_linked:
        visited.add(n)
        n=n.inputs[0].links[0].from_node
        if n.type=='GROUP' and n.node_tree and (n.get('ll_stack') or n.get('ll_finish')):
            found.append(n)
    return found[::-1]


def describe(s):
    records=[]
    for n in stack(s):
        values={}
        for v in list(n.inputs)[1:]:
            x=v.default_value
            values[v.name]=None if v.is_linked else list(x) if hasattr(x,'__iter__') and not isinstance(x,str) else x
        records.append(dict(label=n.label,kind=n.get('ll_kind','edge'),source=n.get('ll_source',''),
                      active=not n.mute and bool(s.render.use_compositing),controls=values,
                      stock=n.get('ll_stock',''), response=n.get('ll_response',''), effect=n.get('ll_fx','')))
    return records


def append_group(ctx,factory,label,kind,source):
    n=insert(ctx.scene,ctx.view_layer.name,factory,'LL • '+label,'ll_stack')
    n['ll_kind']=kind
    n['ll_source']=source
    return n


class LL_OT_Layer(bpy.types.Operator):
    bl_idname='lens_lab.layer'
    bl_label='Edit finish'
    bl_options={'UNDO'}
    bl_description='Toggle or remove this one layer of the scene finish'
    node: bpy.props.StringProperty()
    action: bpy.props.EnumProperty(items=[('TOGGLE','Bypass',''),('REMOVE','Remove','')])

    def execute(self,context):
        s=context.scene
        n=next((n for n in stack(s) if n.name==self.node),None)
        if not n:
            return {'CANCELLED'}
        if self.action=='REMOVE' and (not n.inputs[0].is_linked or len(n.outputs[0].links)!=1):
            self.report({'WARNING'},'Custom wiring detected. Remove this layer from the node editor')
            return {'CANCELLED'}
        # A scene-local copy has its own node objects, links and sockets.
        t=local_tree(s)
        n=t.nodes[self.node]
        if self.action=='TOGGLE':
            n.mute=not n.mute
            return {'FINISHED'}
        dest=n.outputs[0].links[0].to_socket
        src=n.inputs[0].links[0].from_socket
        sub=n.node_tree
        t.links.new(src,dest)
        t.nodes.remove(n)
        if sub.users==0:
            bpy.data.node_groups.remove(sub)
        return {'FINISHED'}


def controls(l,n,expanded=True):
    row=l.row(align=True)
    row.prop(n,'show_options',text=n.label.replace('LL • ',''),icon='TRIA_DOWN' if n.show_options else 'TRIA_RIGHT',emboss=False)
    op=row.operator('lens_lab.layer',text='',icon='HIDE_ON' if n.mute else 'HIDE_OFF')
    op.node=n.name
    op.action='TOGGLE'
    op=row.operator('lens_lab.layer',text='',icon='X')
    op.node=n.name
    op.action='REMOVE'
    if n.show_options:
        col=l.column(align=True)
        for i in list(n.inputs)[1:]:
            if not i.is_linked:
                col.prop(i,'default_value',text=i.name,slider=i.type=='VALUE')
