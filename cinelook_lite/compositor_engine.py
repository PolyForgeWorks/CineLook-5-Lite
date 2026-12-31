# SPDX-License-Identifier: GPL-3.0-or-later

"""Blender 5.3+ & 4.2 Real-Time Viewport Compositor Engine for CineLook 5 Lite v2.0."""

import bpy

COMP_GROUP_NAME = "CineLook5Lite_Compositor"

FALSE_COLOR_STOPS = (
    (0.00, (0.22, 0.00, 0.36, 1.0)),
    (0.14, (0.04, 0.10, 0.62, 1.0)),
    (0.32, (0.00, 0.56, 0.85, 1.0)),
    (0.47, (0.20, 0.22, 0.25, 1.0)),
    (0.56, (0.08, 0.78, 0.26, 1.0)),
    (0.62, (0.08, 0.78, 0.26, 1.0)),
    (0.66, (0.52, 0.54, 0.56, 1.0)),
    (0.71, (0.98, 0.48, 0.64, 1.0)),
    (0.78, (0.98, 0.86, 0.10, 1.0)),
    (0.88, (1.00, 0.42, 0.04, 1.0)),
    (0.95, (0.96, 0.04, 0.04, 1.0)),
)


def _set_input(node, name_or_idx, value):
    try:
        node.inputs[name_or_idx].default_value = value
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

    if bpy.app.version < (5, 0, 0) and not scene.use_nodes:
        scene.use_nodes = True
    return scene.node_tree, False


def _build_false_color(nodes, links, src_sock):
    bw = nodes.new("CompositorNodeRGBToBW")
    bw.location = (1180, -340)
    links.new(src_sock, bw.inputs[0])

    m_max = nodes.new("ShaderNodeMath")
    m_max.operation = "MAXIMUM"
    m_max.location = (1360, -340)
    m_max.inputs[1].default_value = 1e-5
    links.new(bw.outputs[0], m_max.inputs[0])

    m_div = nodes.new("ShaderNodeMath")
    m_div.operation = "DIVIDE"
    m_div.location = (1540, -340)
    m_div.inputs[1].default_value = 0.18
    links.new(m_max.outputs[0], m_div.inputs[0])

    m_log = nodes.new("ShaderNodeMath")
    m_log.operation = "LOGARITHM"
    m_log.location = (1720, -340)
    m_log.inputs[1].default_value = 2.0
    links.new(m_div.outputs[0], m_log.inputs[0])

    mr = nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.location = (1900, -340)
    mr.inputs["From Min"].default_value = -6.5
    mr.inputs["From Max"].default_value = 4.5
    mr.inputs["To Min"].default_value = 0.0
    mr.inputs["To Max"].default_value = 1.0
    links.new(m_log.outputs[0], mr.inputs["Value"])

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (2080, -340)
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    while len(cr.elements) > 2:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = FALSE_COLOR_STOPS[0][0]
    cr.elements[0].color = FALSE_COLOR_STOPS[0][1]
    cr.elements[1].position = FALSE_COLOR_STOPS[-1][0]
    cr.elements[1].color = FALSE_COLOR_STOPS[-1][1]
    for pos, col in FALSE_COLOR_STOPS[1:-1]:
        el = cr.elements.new(pos)
        el.color = col
    links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    return ramp.outputs["Color"]


def _build_split_wipe(nodes, links, raw_sock, graded_sock, wipe_pos):
    pos = max(0.02, min(0.98, float(wipe_pos)))
    w_right = 1.0 - pos
    cx_right = pos + w_right * 0.5
    bmask = nodes.new("CompositorNodeBoxMask")
    bmask.location = (1380, 260)
    _set_input(bmask, 3, (cx_right, 0.5))
    _set_input(bmask, 4, (w_right, 1.0))

    wmix = nodes.new("ShaderNodeMix")
    wmix.data_type = "RGBA"
    wmix.clamp_factor = True
    wmix.location = (1620, 160)
    links.new(bmask.outputs[0], wmix.inputs[0])
    links.new(raw_sock, wmix.inputs[6])
    links.new(graded_sock, wmix.inputs[7])

    dmask = nodes.new("CompositorNodeBoxMask")
    dmask.location = (1620, 360)
    _set_input(dmask, 3, (pos, 0.5))
    _set_input(dmask, 4, (0.0028, 1.0))

    dmix = nodes.new("ShaderNodeMix")
    dmix.data_type = "RGBA"
    dmix.clamp_factor = True
    dmix.location = (1860, 160)
    dmix.inputs[7].default_value = (1.0, 0.80, 0.14, 1.0)
    links.new(dmask.outputs[0], dmix.inputs[0])
    links.new(wmix.outputs[2], dmix.inputs[6])
    return dmix.outputs[2]


def build_or_update_cinelook(scene, props):
    nt, is_v5 = _get_or_create_comp_tree(scene)
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    rl = nodes.new("CompositorNodeRLayers")
    rl.location = (-1200, 0)
    raw_sock = rl.outputs["Image"]
    cur_sock = raw_sock

    if props.bloom_strength > 0.005:
        bloom = nodes.new("CompositorNodeGlare")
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
    cb.location = (-400, 120)
    _set_input(cb, 1, 1.0)
    _set_menu(cb, 2, ("Lift/Gamma/Gain",))
    _set_input(cb, 4, tuple(props.lift))
    _set_input(cb, 6, tuple(props.gamma))
    _set_input(cb, 8, tuple(props.gain))
    links.new(cur_sock, cb.inputs[0])
    cur_sock = cb.outputs[0]

    bc = nodes.new("CompositorNodeBrightContrast")
    bc.location = (-140, 120)
    _set_input(bc, "Brightness", props.brightness)
    _set_input(bc, "Contrast", props.contrast)
    links.new(cur_sock, bc.inputs[0])
    cur_sock = bc.outputs[0]

    hs = nodes.new("CompositorNodeHueSat")
    hs.location = (80, 120)
    _set_input(hs, "Hue", 0.5)
    _set_input(hs, "Saturation", props.saturation)
    _set_input(hs, "Value", 1.0)
    _set_input(hs, "Factor", 1.0)
    links.new(cur_sock, hs.inputs[0])
    cur_sock = hs.outputs[0]

    if props.sharpen > 0.005:
        flt = nodes.new("CompositorNodeFilter")
        flt.location = (300, 120)
        _set_input(flt, 1, props.sharpen)
        _set_menu(flt, 2, ("Diamond Sharpen", "Sharpen"))
        links.new(cur_sock, flt.inputs[0])
        cur_sock = flt.outputs[0]

    if props.dispersion > 0.0005:
        ld = nodes.new("CompositorNodeLensdist")
        ld.location = (520, 120)
        _set_input(ld, 2, 0.0)
        _set_input(ld, 3, props.dispersion)
        _set_input(ld, 5, True)
        links.new(cur_sock, ld.inputs[0])
        cur_sock = ld.outputs[0]

    if props.vignette > 0.005:
        emask = nodes.new("CompositorNodeEllipseMask")
        emask.location = (300, -240)
        _set_input(emask, 3, (0.5, 0.5))
        _set_input(emask, 4, (0.78, 0.74))
        vblur = nodes.new("CompositorNodeBlur")
        vblur.location = (520, -240)
        _set_input(vblur, 1, (260.0, 260.0))
        _set_menu(vblur, 2, ("Gaussian",))
        links.new(emask.outputs[0], vblur.inputs[0])

        vmul = nodes.new("ShaderNodeMix")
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
        noise.location = (740, -260)
        if getattr(props, "animate_grain", True):
            noise.noise_dimensions = "4D"
            try:
                drv = noise.inputs["W"].driver_add("default_value").driver
                drv.expression = "frame * 0.37"
            except Exception:
                noise.inputs["W"].default_value = float(scene.frame_current) * 0.37
        noise.inputs["Scale"].default_value = 320.0
        noise.inputs["Detail"].default_value = 4.0
        noise.inputs["Roughness"].default_value = 0.75

        gmix = nodes.new("ShaderNodeMix")
        gmix.data_type = "RGBA"
        gmix.blend_type = "OVERLAY"
        gmix.clamp_factor = True
        gmix.location = (960, 40)
        gmix.inputs[0].default_value = props.grain * 0.45
        links.new(cur_sock, gmix.inputs[6])
        links.new(noise.outputs["Fac"], gmix.inputs[7])
        cur_sock = gmix.outputs[2]

    master_mix = nodes.new("ShaderNodeMix")
    master_mix.data_type = "RGBA"
    master_mix.blend_type = "MIX"
    master_mix.clamp_factor = True
    master_mix.location = (1180, 40)
    master_mix.inputs[0].default_value = 0.0 if props.bypass else props.intensity
    links.new(raw_sock, master_mix.inputs[6])
    links.new(cur_sock, master_mix.inputs[7])
    final_sock = master_mix.outputs[2]

    if getattr(props, "false_color", False):
        final_sock = _build_false_color(nodes, links, raw_sock)
    elif getattr(props, "split_wipe", False):
        final_sock = _build_split_wipe(nodes, links, raw_sock, final_sock, props.wipe_position)

    if is_v5:
        out = nodes.new("NodeGroupOutput")
        out.location = (2320, 40)
        links.new(final_sock, out.inputs[0])
    else:
        out = nodes.new("CompositorNodeComposite")
        out.location = (2320, 40)
        links.new(final_sock, out.inputs[0])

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
