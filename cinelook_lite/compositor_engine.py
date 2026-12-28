# SPDX-License-Identifier: GPL-3.0-or-later

"""Blender 5.3+ Native Real-Time Viewport Compositor Engine for CineLook 5 Lite."""

import bpy

COMP_GROUP_NAME = "CineLook5Lite_Compositor"


def _set_input(node, name_or_idx, value):
    try:
        sock = node.inputs[name_or_idx]
        sock.default_value = value
        return True
    except Exception:
        return False


def _set_menu(node, name_or_idx, candidates):
    sock = node.inputs[name_or_idx]
    for c in candidates:
        try:
            sock.default_value = c
            return c
        except Exception:
            continue
    return None


def enable_viewport_compositor(context):
    if not context or not context.screen:
        return
    for area in context.screen.areas:
        if area.type == "VIEW_3D":
            for space in area.spaces:
                if space.type == "VIEW_3D" and hasattr(space.shading, "use_compositor"):
                    space.shading.use_compositor = "ALWAYS"


def _get_or_create_comp_tree(scene):
    if hasattr(scene, "compositing_node_group"):
        ng = scene.compositing_node_group
        if ng is None or ng.name != COMP_GROUP_NAME:
            ng = bpy.data.node_groups.get(COMP_GROUP_NAME)
            if ng is None:
                ng = bpy.data.node_groups.new(name=COMP_GROUP_NAME, type="CompositorNodeTree")
            scene.compositing_node_group = ng
        has_out = any(getattr(item, "in_out", None) == "OUTPUT" for item in ng.interface.items_tree)
        if not has_out:
            ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        return ng, True

    if not scene.use_nodes:
        scene.use_nodes = True
    return scene.node_tree, False


def build_or_update_cinelook(scene, props):
    nt, is_v5 = _get_or_create_comp_tree(scene)
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    rl = nodes.new("CompositorNodeRLayers")
    rl.name = "CL5L_RenderLayers"
    rl.location = (-1200, 0)
    cur_sock = rl.outputs["Image"]

    bloom = nodes.new("CompositorNodeGlare")
    bloom.name = "CL5L_Bloom"
    bloom.location = (-920, 120)
    _set_menu(bloom, 1, ("Fog Glow", "Bloom"))
    _set_menu(bloom, 2, ("High", "Medium"))
    _set_input(bloom, 3, props.bloom_threshold)
    _set_input(bloom, 4, 0.25)
    _set_input(bloom, 7, props.bloom_strength)
    _set_input(bloom, 9, tuple(props.bloom_tint))
    _set_input(bloom, 10, props.bloom_size)
    links.new(cur_sock, bloom.inputs[0])
    cur_sock = bloom.outputs[0]

    if props.flare_strength > 0.005:
        flare = nodes.new("CompositorNodeGlare")
        flare.name = "CL5L_AnamorphicFlare"
        flare.location = (-660, 120)
        _set_menu(flare, 1, ("Streaks",))
        _set_menu(flare, 2, ("High", "Medium"))
        _set_input(flare, 3, props.flare_threshold)
        _set_input(flare, 7, props.flare_strength)
        _set_input(flare, 9, tuple(props.flare_tint))
        _set_input(flare, 11, 2)
        _set_input(flare, 12, 0.0)
        _set_input(flare, 13, 3)
        _set_input(flare, 14, 0.92)
        links.new(cur_sock, flare.inputs[0])
        cur_sock = flare.outputs[0]

    cb = nodes.new("CompositorNodeColorBalance")
    cb.name = "CL5L_ColorBalance"
    cb.location = (-400, 120)
    _set_input(cb, 1, 1.0)
    _set_menu(cb, 2, ("Lift/Gamma/Gain",))
    _set_input(cb, 4, tuple(props.lift))
    _set_input(cb, 6, tuple(props.gamma))
    _set_input(cb, 8, tuple(props.gain))
    links.new(cur_sock, cb.inputs[0])
    cur_sock = cb.outputs[0]

    bc = nodes.new("CompositorNodeBrightContrast")
    bc.name = "CL5L_BrightContrast"
    bc.location = (-140, 120)
    _set_input(bc, "Brightness", props.brightness)
    _set_input(bc, "Contrast", props.contrast)
    links.new(cur_sock, bc.inputs[0])
    cur_sock = bc.outputs[0]

    hs = nodes.new("CompositorNodeHueSat")
    hs.name = "CL5L_HueSat"
    hs.location = (80, 120)
    _set_input(hs, "Hue", 0.5)
    _set_input(hs, "Saturation", props.saturation)
    _set_input(hs, "Value", 1.0)
    _set_input(hs, "Factor", 1.0)
    links.new(cur_sock, hs.inputs[0])
    cur_sock = hs.outputs[0]

    if props.sharpen > 0.005:
        flt = nodes.new("CompositorNodeFilter")
        flt.name = "CL5L_Sharpen"
        flt.location = (300, 120)
        _set_input(flt, 1, props.sharpen)
        _set_menu(flt, 2, ("Diamond Sharpen", "Sharpen"))
        links.new(cur_sock, flt.inputs[0])
        cur_sock = flt.outputs[0]

    if props.dispersion > 0.0005:
        ld = nodes.new("CompositorNodeLensdist")
        ld.name = "CL5L_LensDist"
        ld.location = (520, 120)
        _set_input(ld, 2, 0.0)
        _set_input(ld, 3, props.dispersion)
        _set_input(ld, 5, True)
        links.new(cur_sock, ld.inputs[0])
        cur_sock = ld.outputs[0]

    if props.vignette > 0.005:
        emask = nodes.new("CompositorNodeEllipseMask")
        emask.name = "CL5L_VignetteMask"
        emask.location = (300, -240)
        _set_input(emask, 3, (0.5, 0.5))
        _set_input(emask, 4, (0.78, 0.74))

        vblur = nodes.new("CompositorNodeBlur")
        vblur.name = "CL5L_VignetteBlur"
        vblur.location = (520, -240)
        _set_input(vblur, 1, (260.0, 260.0))
        _set_menu(vblur, 2, ("Gaussian",))
        links.new(emask.outputs[0], vblur.inputs[0])

        vmul = nodes.new("ShaderNodeMix")
        vmul.name = "CL5L_VignetteMix"
        vmul.data_type = "RGBA"
        vmul.blend_type = "MULTIPLY"
        vmul.clamp_factor = True
        vmul.location = (740, 40)
        vmul.inputs[0].default_value = props.vignette
        links.new(cur_sock, vmul.inputs[6])
        links.new(vblur.outputs[0], vmul.inputs[7])
        cur_sock = vmul.outputs[2]

    if props.grain > 0.005:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.name = "CL5L_FilmGrainNoise"
        noise.location = (740, -260)
        noise.inputs["Scale"].default_value = 320.0
        noise.inputs["Detail"].default_value = 4.0
        noise.inputs["Roughness"].default_value = 0.75

        gmix = nodes.new("ShaderNodeMix")
        gmix.name = "CL5L_FilmGrainMix"
        gmix.data_type = "RGBA"
        gmix.blend_type = "OVERLAY"
        gmix.clamp_factor = True
        gmix.location = (960, 40)
        gmix.inputs[0].default_value = props.grain * 0.45
        links.new(cur_sock, gmix.inputs[6])
        links.new(noise.outputs["Fac"], gmix.inputs[7])
        cur_sock = gmix.outputs[2]

    master_mix = nodes.new("ShaderNodeMix")
    master_mix.name = "CL5L_MasterIntensity"
    master_mix.data_type = "RGBA"
    master_mix.blend_type = "MIX"
    master_mix.clamp_factor = True
    master_mix.location = (1180, 40)
    master_mix.inputs[0].default_value = 0.0 if props.bypass else props.intensity
    links.new(rl.outputs["Image"], master_mix.inputs[6])
    links.new(cur_sock, master_mix.inputs[7])

    if is_v5:
        out = nodes.new("NodeGroupOutput")
        out.name = "CL5L_Output"
        out.location = (1420, 40)
        links.new(master_mix.outputs[2], out.inputs[0])
    else:
        out = nodes.new("CompositorNodeComposite")
        out.name = "CL5L_Output"
        out.location = (1420, 40)
        links.new(master_mix.outputs[2], out.inputs[0])

    return nt


def remove_cinelook(scene):
    if hasattr(scene, "compositing_node_group"):
        ng = scene.compositing_node_group
        if ng and ng.name == COMP_GROUP_NAME:
            scene.compositing_node_group = None
            if ng.users == 0:
                bpy.data.node_groups.remove(ng)
            return True
    return False
