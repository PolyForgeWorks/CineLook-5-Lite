# SPDX-License-Identifier: GPL-3.0-or-later

"""Minimalist 3D Viewport AgX False Color Legend HUD for CineLook 5 Lite v2.0."""

import blf
import bpy
import gpu
from gpu_extras.batch import batch_for_shader

_DRAW_HANDLE = None

_LEGEND_ITEMS = (
    ("<-5.5", (0.22, 0.00, 0.36, 1.0)),
    ("-4.5", (0.04, 0.10, 0.62, 1.0)),
    ("-2.5", (0.00, 0.56, 0.85, 1.0)),
    ("18% GREY", (0.08, 0.78, 0.26, 1.0)),
    ("+1.2 SKIN", (0.98, 0.48, 0.64, 1.0)),
    ("+2.2 HI", (0.98, 0.86, 0.10, 1.0)),
    ("+3.2", (1.00, 0.42, 0.04, 1.0)),
    ("CLIP", (0.96, 0.04, 0.04, 1.0)),
)


def _draw_rect(shader, x, y, w, h, color):
    verts = ((x, y), (x + w, y), (x + w, y + h), (x, y + h))
    batch = batch_for_shader(shader, "TRI_FAN", {"pos": verts})
    shader.bind()
    shader.uniform_float("color", color)
    batch.draw(shader)


def _draw_hud():
    ctx = bpy.context
    scene = getattr(ctx, "scene", None)
    if scene is None or not hasattr(scene, "cinelook_lite"):
        return
    props = scene.cinelook_lite
    if not getattr(props, "false_color", False):
        return
    region = ctx.region
    if region is None:
        return
    try:
        shader = gpu.shader.from_builtin("UNIFORM_COLOR")
    except Exception:
        return

    swatch_w = 68
    pad = 10
    total_w = len(_LEGEND_ITEMS) * swatch_w + pad * 2
    total_h = 48
    x0 = max(16.0, (region.width - total_w) * 0.5)
    y0 = 20.0

    gpu.state.blend_set("ALPHA")
    _draw_rect(shader, x0, y0, total_w, total_h, (0.06, 0.08, 0.11, 0.86))
    font_id = 0
    blf.size(font_id, 11)
    for idx, (lbl, col) in enumerate(_LEGEND_ITEMS):
        sx = x0 + pad + idx * swatch_w
        _draw_rect(shader, sx + 2, y0 + 24, swatch_w - 4, 14, col)
        tw, _ = blf.dimensions(font_id, lbl)
        blf.color(font_id, 0.92, 0.95, 0.98, 1.0)
        blf.position(font_id, sx + (swatch_w - tw) * 0.5, y0 + 7, 0)
        blf.draw(font_id, lbl)
    gpu.state.blend_set("NONE")


def register():
    global _DRAW_HANDLE
    if _DRAW_HANDLE is None:
        _DRAW_HANDLE = bpy.types.SpaceView3D.draw_handler_add(_draw_hud, (), "WINDOW", "POST_PIXEL")


def unregister():
    global _DRAW_HANDLE
    if _DRAW_HANDLE is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_DRAW_HANDLE, "WINDOW")
        _DRAW_HANDLE = None
