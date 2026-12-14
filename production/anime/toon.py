"""Cel-shaded (anime) materials for Cycles, with ink outlines.

Cycles has no Shader-to-RGB, so the light is worked out in the shader: the surface normal is
dotted with the key-light direction and cut into hard bands by a constant colour ramp; a rim
band lights the edges. Everything goes out through Emission, so the look does not depend on
render samples. Outlines use an inverted hull (Solidify with flipped normals) whose material
is transparent on back faces, so only the hull's far side shows, as an ink rim.
"""
import math

import bpy

KEY = [0.55, -0.45, 0.70]     # direction *towards* the key light (world), set by set_key()


def srgb(c):
    """sRGB 0..1 (as picked by eye) -> linear."""
    def f(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(v) for v in c[:3])


def set_key(vec):
    n = math.sqrt(sum(v * v for v in vec))
    KEY[:] = [v / n for v in vec]


def toon(name, color, shade=0.62, rim=0.18, spec=0.0, emit=1.0):
    """color: sRGB tuple. shade: brightness of the shadow band (0..1)."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial')
    geo = N.new('ShaderNodeNewGeometry')
    key = N.new('ShaderNodeCombineXYZ')
    key.inputs[0].default_value, key.inputs[1].default_value, key.inputs[2].default_value = KEY
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    L.new(geo.outputs['Normal'], dot.inputs[0]); L.new(key.outputs[0], dot.inputs[1])
    ramp = N.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0
    cr.elements[0].color = (shade, shade, shade, 1)
    cr.elements[1].position = 0.08
    cr.elements[1].color = (1, 1, 1, 1)
    e = cr.elements.new(0.92)
    e.color = (1 + spec, 1 + spec, 1 + spec, 1)
    L.new(dot.outputs['Value'], ramp.inputs['Fac'])
    base = N.new('ShaderNodeRGB'); base.outputs[0].default_value = (*srgb(color), 1)
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    L.new(base.outputs[0], mul.inputs['A']); L.new(ramp.outputs['Color'], mul.inputs['B'])
    col = mul.outputs['Result']
    if rim > 0:
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
        rr = N.new('ShaderNodeValToRGB'); rr.color_ramp.interpolation = 'CONSTANT'
        rr.color_ramp.elements[0].color = (0, 0, 0, 1)
        rr.color_ramp.elements[1].position = 0.75
        rr.color_ramp.elements[1].color = (rim, rim * 0.92, rim * 0.8, 1)
        L.new(lw.outputs['Facing'], rr.inputs['Fac'])
        add = N.new('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'ADD'
        add.inputs['Factor'].default_value = 1.0
        L.new(col, add.inputs['A']); L.new(rr.outputs['Color'], add.inputs['B'])
        col = add.outputs['Result']
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = emit
    L.new(col, em.inputs['Color'])
    L.new(em.outputs[0], out.inputs['Surface'])
    return m


def flat(name, color, emit=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*srgb(color), 1)
    em.inputs['Strength'].default_value = emit
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def ink():
    m = bpy.data.materials.get('ink')
    if m:
        return m
    m = bpy.data.materials.new('ink')
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.02, 0.012, 0.01, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], mx.inputs['Fac'])
    # the hull's camera-facing side is back-facing (flipped normals): hide it, so only
    # the far side shows, as a rim around the silhouette
    nt.links.new(em.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


def outline(ob, width=0.006):
    """Inverted-hull outline on a mesh object."""
    if ob.type != 'MESH':
        return
    mats = ob.data.materials
    if 'ink' not in [m.name for m in mats if m]:
        mats.append(ink())
    sol = ob.modifiers.new('outline', 'SOLIDIFY')
    sol.thickness = width
    sol.offset = 1.0
    sol.use_flip_normals = True
    sol.use_rim = False
    sol.material_offset = len(mats) - 1
    sol.use_quality_normals = True
