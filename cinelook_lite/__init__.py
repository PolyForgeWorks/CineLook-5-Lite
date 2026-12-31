# SPDX-License-Identifier: GPL-3.0-or-later

if "bpy" in locals():
    import importlib

    importlib.reload(presets)
    importlib.reload(compositor_engine)
    importlib.reload(hud)
else:
    from . import compositor_engine, hud, presets

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatProperty, FloatVectorProperty, StringProperty
from bpy.types import Operator, Panel, PropertyGroup

bl_info = {
    "name": "CineLook 5 Lite",
    "author": "PolyForgeWorks",
    "version": (2, 0, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar (N) > CineLook 5",
    "description": "Free Real-Time Viewport Film Grading (3 Stocks), AgX False Color Exposure Meter & Interactive Split-Screen Wipe (Blender 4.2 - 5.3+)",
    "category": "Compositing",
}

_UPDATING = False


def _on_param_update(self, context):
    if _UPDATING:
        return
    if context and context.scene:
        compositor_engine.build_or_update_cinelook(context.scene, self)
        for area in getattr(context.screen, "areas", ()):
            if area.type == "VIEW_3D":
                area.tag_redraw()


class CineLookLiteProps(PropertyGroup):
    preset_look: EnumProperty(name="Cinema Look", items=presets.PRESET_ITEMS, default="KODAK_2383")
    intensity: FloatProperty(name="Look Intensity", default=1.0, min=0.0, max=1.0, update=_on_param_update)
    bypass: BoolProperty(name="Bypass (Show Raw)", default=False, update=_on_param_update)
    split_wipe: BoolProperty(name="Split-Screen Wipe", description="Compare RAW (left) vs Graded (right) live in viewport", default=False, update=_on_param_update)
    wipe_position: FloatProperty(name="Split", default=0.5, min=0.02, max=0.98, subtype="FACTOR", update=_on_param_update)
    false_color: BoolProperty(name="AgX False Color Exposure Meter", description="Calibrated 10-band log2-stop exposure meter (Green=18% Grey, Pink=Skin, Red=Clip)", default=False, update=_on_param_update)

    lift: FloatVectorProperty(name="Shadows (Lift)", subtype="COLOR", size=4, min=0.5, max=1.5, default=(0.96, 1.00, 1.04, 1.0), update=_on_param_update)
    gamma: FloatVectorProperty(name="Midtones (Gamma)", subtype="COLOR", size=4, min=0.5, max=1.5, default=(1.03, 1.00, 0.96, 1.0), update=_on_param_update)
    gain: FloatVectorProperty(name="Highlights (Gain)", subtype="COLOR", size=4, min=0.5, max=1.5, default=(1.12, 1.03, 0.90, 1.0), update=_on_param_update)

    saturation: FloatProperty(name="Saturation", default=1.16, min=0.0, max=2.0, update=_on_param_update)
    contrast: FloatProperty(name="Contrast", default=0.14, min=-1.0, max=1.0, precision=3, update=_on_param_update)
    brightness: FloatProperty(name="Exposure Lift", default=0.02, min=-1.0, max=1.0, precision=3, update=_on_param_update)

    bloom_strength: FloatProperty(name="Bloom / Halation", default=0.62, min=0.0, max=1.5, update=_on_param_update)
    bloom_threshold: FloatProperty(name="Bloom Threshold", default=0.75, min=0.1, max=4.0, update=_on_param_update)
    bloom_size: FloatProperty(name="Bloom Spread", default=0.72, min=0.1, max=1.0, update=_on_param_update)
    bloom_tint: FloatVectorProperty(name="Bloom Tint", subtype="COLOR", size=4, min=0.0, max=1.0, default=(1.0, 0.76, 0.48, 1.0), update=_on_param_update)

    flare_strength: FloatProperty(name="Anamorphic Flare", default=0.18, min=0.0, max=1.5, update=_on_param_update)
    flare_threshold: FloatProperty(name="Flare Threshold", default=1.0, min=0.1, max=4.0, update=_on_param_update)
    flare_tint: FloatVectorProperty(name="Flare Tint", subtype="COLOR", size=4, min=0.0, max=1.0, default=(1.0, 0.80, 0.55, 1.0), update=_on_param_update)

    dispersion: FloatProperty(name="Chromatic Dispersion", default=0.008, min=0.0, max=0.08, precision=3, update=_on_param_update)
    vignette: FloatProperty(name="Lens Vignette", default=0.34, min=0.0, max=0.9, update=_on_param_update)
    grain: FloatProperty(name="35mm Film Grain", default=0.14, min=0.0, max=1.0, update=_on_param_update)
    animate_grain: BoolProperty(name="Animate Grain Per Frame", default=True, update=_on_param_update)
    sharpen: FloatProperty(name="Micro-Sharpen", default=0.12, min=0.0, max=0.6, update=_on_param_update)

    status_text: StringProperty(name="Status", default="Ready")


def apply_preset_dict(props, pdata):
    global _UPDATING
    _UPDATING = True
    try:
        for key in (
            "lift", "gamma", "gain", "saturation", "contrast", "brightness",
            "bloom_strength", "bloom_threshold", "bloom_size", "bloom_tint",
            "flare_strength", "flare_threshold", "flare_tint",
            "dispersion", "vignette", "grain", "sharpen",
        ):
            if key in pdata:
                setattr(props, key, pdata[key])
        props.bypass = False
    finally:
        _UPDATING = False


class CINELOOKLITE_OT_apply(Operator):
    bl_idname = "cinelooklite.apply"
    bl_label = "Apply Film Look"
    bl_description = "Enable Blender Real-Time Viewport Compositor and apply selected cinema film look"
    bl_options = {"REGISTER", "UNDO"}

    look_key: StringProperty(name="Look Key", default="")

    def execute(self, context):
        props = context.scene.cinelook_lite
        key = self.look_key or props.preset_look
        if key not in presets.PRESETS:
            self.report({"ERROR"}, f"Unknown look: {key}")
            return {"CANCELLED"}
        props.preset_look = key
        pdata = presets.PRESETS[key]
        apply_preset_dict(props, pdata)
        compositor_engine.enable_viewport_compositor(context)
        compositor_engine.build_or_update_cinelook(context.scene, props)
        props.status_text = f"Active Look: {pdata['label']}"
        self.report({"INFO"}, props.status_text)
        return {"FINISHED"}


class CINELOOKLITE_OT_bypass(Operator):
    bl_idname = "cinelooklite.bypass"
    bl_label = "Toggle Raw / Graded"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = context.scene.cinelook_lite
        props.bypass = not props.bypass
        return {"FINISHED"}


class CINELOOKLITE_OT_remove(Operator):
    bl_idname = "cinelooklite.remove"
    bl_label = "Remove CineLook"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        compositor_engine.remove_cinelook(context.scene)
        context.scene.cinelook_lite.false_color = False
        context.scene.cinelook_lite.status_text = "CineLook removed"
        return {"FINISHED"}


class CINELOOKLITE_PT_main(Panel):
    bl_label = "CineLook 5 Lite v2.0"
    bl_idname = "CINELOOKLITE_PT_main"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "CineLook 5"

    def draw(self, context):
        layout = self.layout
        props = context.scene.cinelook_lite

        box = layout.box()
        box.label(text="1. Free Cinema Looks (3 Stocks)", icon="CAMERA_DATA")
        box.prop(props, "preset_look", text="")

        row = box.row(align=True)
        row.scale_y = 1.3
        op = row.operator("cinelooklite.apply", text="Apply Film Look", icon="SHADING_RENDERED")
        op.look_key = ""

        grid = box.grid_flow(columns=3, align=True)
        for key, pdata in presets.PRESETS.items():
            b = grid.operator("cinelooklite.apply", text=pdata["short"], depress=(props.preset_look == key))
            b.look_key = key

        row2 = box.row(align=True)
        row2.prop(props, "intensity", slider=True)
        row2.operator("cinelooklite.bypass", text="RAW" if not props.bypass else "GRADED", depress=props.bypass)

        wrow = box.row(align=True)
        wrow.prop(props, "split_wipe", toggle=True, icon="MOD_MIRROR")
        if props.split_wipe:
            wrow.prop(props, "wipe_position", slider=True)

        # Free AgX False Color Exposure Meter
        mbox = layout.box()
        mbox.label(text="2. Exposure Monitor (Free in v2.0)", icon="VIEW_CAMERA")
        mbox.prop(props, "false_color", toggle=True, icon="COLOR")

        obox = layout.box()
        obox.label(text="3. Halation & Anamorphic Flare", icon="LIGHT_SUN")
        col = obox.column(align=True)
        col.prop(props, "bloom_strength")
        col.prop(props, "bloom_threshold")
        col.prop(props, "bloom_tint")
        col.separator()
        col.prop(props, "flare_strength")
        if props.flare_strength > 0.005:
            col.prop(props, "flare_threshold")
            col.prop(props, "flare_tint")

        cbox = layout.box()
        cbox.label(text="4. 3-Way Film Grade & Finishing", icon="COLOR")
        col = cbox.column(align=True)
        col.prop(props, "lift")
        col.prop(props, "gamma")
        col.prop(props, "gain")
        col.separator()
        col.prop(props, "contrast")
        col.prop(props, "saturation")
        col.prop(props, "dispersion")
        col.prop(props, "vignette")
        col.prop(props, "grain")
        col.prop(props, "animate_grain")
        col.prop(props, "sharpen")

        layout.operator("cinelooklite.remove", icon="TRASH")
        if props.status_text:
            layout.label(text=props.status_text, icon="INFO")

        ubox = layout.box()
        ubox.label(text="CineLook 5 Pro v2.0 Unlocks:", icon="SOLO_ON")
        ubox.label(text="• 10 Film Stocks (+Halation, Desert, Velvia, Bleach)")
        ubox.label(text="• Highlight Zebra Clipping & Shadow Monitor")
        ubox.label(text="• Per-Camera Auto-Switching + Cinema Letterbox")
        ubox.label(text="• 1-Click .cube 3D LUT Exporter & .json Presets")
        urow = ubox.row()
        urow.scale_y = 1.25
        op = urow.operator("wm.url_open", text="Unlock Pro v2.0 — $14.25 (25% OFF)", icon="URL")
        op.url = "https://polyforgeworks.gumroad.com/l/rhbkbk/CINE25"

        fbox = layout.box()
        fbox.label(text="Need Help or Feature Request?", icon="HELP")
        fbox.label(text="Email: codesummer369@gmail.com")
        frow = fbox.row(align=True)
        eop = frow.operator("wm.url_open", text="Email Support", icon="GREASEPENCIL")
        eop.url = "mailto:codesummer369@gmail.com?subject=CineLook%205%20Lite%20v2.0%20Feedback"
        gop = frow.operator("wm.url_open", text="GitHub Issues", icon="URL")
        gop.url = "https://github.com/PolyForgeWorks/CineLook-5-Lite/issues"


CLASSES = (
    CineLookLiteProps,
    CINELOOKLITE_OT_apply,
    CINELOOKLITE_OT_bypass,
    CINELOOKLITE_OT_remove,
    CINELOOKLITE_PT_main,
)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.cinelook_lite = bpy.props.PointerProperty(type=CineLookLiteProps)
    hud.register()


def unregister():
    hud.unregister()
    if hasattr(bpy.types.Scene, "cinelook_lite"):
        del bpy.types.Scene.cinelook_lite
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
