"""Build reusable Blender 5.3 HD-2D Toon + AOV studio template.

Creates `assets/3d/templates/hd2d_enemy_studio.blend` configured with:
- BLENDER_EEVEE, taa_render_samples=1, use_raytracing=False, filter_size=0.01
- film_transparent=True, use_motion_blur=False, Standard/None color management
- Locked 3/4 Orthographic camera `HD2D_Camera` (texel density helper)
- Hard KeyLight, cool FillLight, crisp RimLight
- Master Node Group `HD2D_ToonShader` (4-band CONSTANT hue-shifted cel shading,
  Layer Weight facing rim light cut at 0.78, AOV `HD2D_Emissive`, AOV `HD2D_Normal`)
- Blender 5.3 Compositor `File Output` writing `albedo`, `emissive`, `normal` PNGs.

Run:
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --gpu-backend opengl \
      --python "tools/enemy_art_workbench/build_hd2d_studio_template.py"
"""

import math
import os
import shutil
import bpy
from mathutils import Euler, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TEMPLATE_PATH = os.path.join(ROOT, "assets", "3d", "templates", "hd2d_enemy_studio.blend")
SMOKE_TMP_DIR = os.path.join(ROOT, "tools", "enemy_art_workbench", "_tmp_template_smoke")

TEXEL_METERS_PER_PX = 0.05  # 64px -> ortho_scale 3.2m; 128px -> ortho_scale 6.4m


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def configure_render_and_color(scene: bpy.types.Scene) -> None:
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 1
    scene.eevee.use_raytracing = False
    scene.render.filter_size = 0.01
    scene.render.film_transparent = True
    scene.render.use_motion_blur = False

    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    scene.render.resolution_x = 256
    scene.render.resolution_y = 256
    scene.render.resolution_percentage = 100
    scene.render.fps = 12
    scene.frame_start = 1
    scene.frame_end = 28

    img = scene.render.image_settings
    img.file_format = "PNG"
    img.color_mode = "RGBA"
    img.color_depth = "8"
    img.compression = 15

    if scene.world is None:
        scene.world = bpy.data.worlds.new("HD2D_World")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.04, 0.05, 0.09, 1.0)
        bg.inputs["Strength"].default_value = 0.25


def ensure_aovs(view_layer: bpy.types.ViewLayer) -> None:
    existing = {a.name: a for a in view_layer.aovs}
    for aov_name in ("HD2D_Emissive", "HD2D_Normal"):
        if aov_name not in existing:
            aov = view_layer.aovs.add()
            aov.name = aov_name
            aov.type = "COLOR"
        else:
            existing[aov_name].type = "COLOR"


def setup_camera_and_lights(scene: bpy.types.Scene) -> None:
    cam_data = bpy.data.cameras.new("HD2D_Camera")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 64 * TEXEL_METERS_PER_PX  # 3.2m default for 64x64
    cam_data.clip_start = 0.1
    cam_data.clip_end = 100.0

    cam_obj = bpy.data.objects.new("HD2D_Camera", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    rot = Euler((math.radians(72.0), 0.0, math.radians(-22.0)), "XYZ")
    cam_obj.rotation_euler = rot
    look_dir = (rot.to_matrix() @ Vector((0.0, 0.0, -1.0))).normalized()
    target = Vector((0.0, 0.0, 0.85))
    cam_obj.location = target - look_dir * 12.0

    # Key Light (hard upper-front 3/4 directional light for crisp cel bands)
    key_data = bpy.data.lights.new("HD2D_KeyLight", type="SUN")
    key_data.energy = 3.2
    key_data.color = (1.0, 0.96, 0.90)
    key_data.angle = math.radians(0.3)
    key_obj = bpy.data.objects.new("HD2D_KeyLight", key_data)
    scene.collection.objects.link(key_obj)
    key_obj.rotation_euler = Euler((math.radians(48.0), math.radians(-18.0), math.radians(-38.0)), "XYZ")

    # Subtle Cool Fill Light
    fill_data = bpy.data.lights.new("HD2D_FillLight", type="SUN")
    fill_data.energy = 0.75
    fill_data.color = (0.55, 0.68, 1.0)
    fill_data.angle = math.radians(15.0)
    fill_obj = bpy.data.objects.new("HD2D_FillLight", fill_data)
    scene.collection.objects.link(fill_obj)
    fill_obj.rotation_euler = Euler((math.radians(78.0), 0.0, math.radians(130.0)), "XYZ")

    # Crisp Rim Light
    rim_data = bpy.data.lights.new("HD2D_RimLight", type="SUN")
    rim_data.energy = 1.4
    rim_data.color = (0.85, 0.92, 1.0)
    rim_data.angle = math.radians(1.0)
    rim_obj = bpy.data.objects.new("HD2D_RimLight", rim_data)
    scene.collection.objects.link(rim_obj)
    rim_obj.rotation_euler = Euler((math.radians(65.0), 0.0, math.radians(155.0)), "XYZ")


def build_toon_node_group() -> bpy.types.ShaderNodeTree:
    if "HD2D_ToonShader" in bpy.data.node_groups:
        bpy.data.node_groups.remove(bpy.data.node_groups["HD2D_ToonShader"])

    ng = bpy.data.node_groups.new("HD2D_ToonShader", "ShaderNodeTree")
    iface = ng.interface

    def add_in(name, socket_type, default):
        s = iface.new_socket(name=name, in_out="INPUT", socket_type=socket_type)
        s.default_value = default
        return s

    iface.new_socket(name="Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    add_in("Deep Shadow", "NodeSocketColor", (0.09, 0.10, 0.22, 1.0))
    add_in("Mid Shadow", "NodeSocketColor", (0.22, 0.24, 0.40, 1.0))
    add_in("Base Color", "NodeSocketColor", (0.48, 0.50, 0.66, 1.0))
    add_in("Highlight", "NodeSocketColor", (0.86, 0.85, 0.78, 1.0))
    add_in("Rim Color", "NodeSocketColor", (0.65, 0.80, 1.0, 1.0))
    rim_s = add_in("Rim Strength", "NodeSocketFloat", 0.45)
    rim_s.min_value = 0.0
    rim_s.max_value = 2.0
    add_in("Emissive Color", "NodeSocketColor", (0.0, 0.0, 0.0, 1.0))
    em_s = add_in("Is Emissive", "NodeSocketFloat", 0.0)
    em_s.min_value = 0.0
    em_s.max_value = 1.0

    nodes = ng.nodes
    links = ng.links

    n_in = nodes.new("NodeGroupInput")
    n_in.location = (-1100, 0)
    n_out = nodes.new("NodeGroupOutput")
    n_out.location = (700, 0)

    # 1. Diffuse BSDF (#FFFFFF) -> Shader to RGB -> RGB to BW
    diff = nodes.new("ShaderNodeBsdfDiffuse")
    diff.location = (-900, 260)
    diff.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    diff.inputs["Roughness"].default_value = 0.0

    s2rgb = nodes.new("ShaderNodeShaderToRGB")
    s2rgb.location = (-700, 260)
    links.new(diff.outputs["BSDF"], s2rgb.inputs["Shader"])

    bw = nodes.new("ShaderNodeRGBToBW")
    bw.location = (-500, 260)
    links.new(s2rgb.outputs["Color"], bw.inputs["Color"])

    # CONSTANT 4-band scalar guide ramp + exact 4-band threshold Color Mix cascade
    # Thresholds match spec: 0.00 (Deep), 0.28 (Mid), 0.55 (Base), 0.85 (Highlight)
    ramp_bands = nodes.new("ShaderNodeValToRGB")
    ramp_bands.location = (-320, 460)
    ramp_bands.color_ramp.interpolation = "CONSTANT"
    elems = ramp_bands.color_ramp.elements
    elems[0].position = 0.0
    elems[0].color = (0.0, 0.0, 0.0, 1.0)
    elems[1].position = 0.28
    elems[1].color = (0.333, 0.333, 0.333, 1.0)
    e2 = ramp_bands.color_ramp.elements.new(0.55)
    e2.color = (0.666, 0.666, 0.666, 1.0)
    e3 = ramp_bands.color_ramp.elements.new(0.85)
    e3.color = (1.0, 1.0, 1.0, 1.0)
    links.new(bw.outputs["Val"], ramp_bands.inputs["Fac"])

    def step_mix(x_pos, y_pos, threshold, in_low_socket, in_high_socket):
        gt = nodes.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.location = (x_pos - 180, y_pos + 110)
        gt.inputs[1].default_value = threshold
        links.new(ramp_bands.outputs["Color"], gt.inputs[0])

        mx = nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.location = (x_pos, y_pos)
        links.new(gt.outputs["Value"], mx.inputs[0])
        links.new(in_low_socket, mx.inputs[6])
        links.new(in_high_socket, mx.inputs[7])
        return mx.outputs[2]

    s01 = step_mix(-100, 260, 0.15, n_in.outputs["Deep Shadow"], n_in.outputs["Mid Shadow"])
    s12 = step_mix(80, 220, 0.50, s01, n_in.outputs["Base Color"])
    s23 = step_mix(260, 180, 0.82, s12, n_in.outputs["Highlight"])

    # 2. Rim Light: Layer Weight (Facing) -> ColorRamp (CONSTANT cut at 0.78) -> Mix Color (ADD)
    lw = nodes.new("ShaderNodeLayerWeight")
    lw.location = (-520, -120)
    lw.inputs["Blend"].default_value = 0.5

    rim_ramp = nodes.new("ShaderNodeValToRGB")
    rim_ramp.location = (-300, -120)
    rim_ramp.color_ramp.interpolation = "CONSTANT"
    rim_ramp.color_ramp.elements[0].position = 0.0
    rim_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rim_ramp.color_ramp.elements[1].position = 0.78
    rim_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    links.new(lw.outputs["Facing"], rim_ramp.inputs["Fac"])

    rim_mul = nodes.new("ShaderNodeMath")
    rim_mul.operation = "MULTIPLY"
    rim_mul.location = (-60, -120)
    links.new(rim_ramp.outputs["Color"], rim_mul.inputs[0])
    links.new(n_in.outputs["Rim Strength"], rim_mul.inputs[1])

    rim_add = nodes.new("ShaderNodeMix")
    rim_add.data_type = "RGBA"
    rim_add.blend_type = "ADD"
    rim_add.clamp_result = True
    rim_add.location = (440, 140)
    links.new(rim_mul.outputs["Value"], rim_add.inputs[0])
    links.new(s23, rim_add.inputs[6])
    links.new(n_in.outputs["Rim Color"], rim_add.inputs[7])

    # 3. Dual Output (Albedo + Emissive)
    em_mix = nodes.new("ShaderNodeMix")
    em_mix.data_type = "RGBA"
    em_mix.location = (440, -60)
    links.new(n_in.outputs["Is Emissive"], em_mix.inputs[0])
    links.new(rim_add.outputs[2], em_mix.inputs[6])
    links.new(n_in.outputs["Emissive Color"], em_mix.inputs[7])

    em_shader = nodes.new("ShaderNodeEmission")
    em_shader.location = (560, 40)
    em_shader.inputs["Strength"].default_value = 1.0
    links.new(em_mix.outputs[2], em_shader.inputs["Color"])
    links.new(em_shader.outputs["Emission"], n_out.inputs["Shader"])

    # AOV Output: HD2D_Emissive (pure black on non-emissive surfaces)
    em_black = nodes.new("ShaderNodeMix")
    em_black.data_type = "RGBA"
    em_black.location = (220, -280)
    em_black.inputs[6].default_value = (0.0, 0.0, 0.0, 1.0)
    links.new(n_in.outputs["Is Emissive"], em_black.inputs[0])
    links.new(n_in.outputs["Emissive Color"], em_black.inputs[7])

    aov_em = nodes.new("ShaderNodeOutputAOV")
    aov_em.aov_name = "HD2D_Emissive"
    aov_em.location = (480, -280)
    links.new(em_black.outputs[2], aov_em.inputs["Color"])

    # 4. AOV Output: HD2D_Normal (World Normal -> Camera Space -> *0.5 + 0.5)
    geom = nodes.new("ShaderNodeNewGeometry")
    geom.location = (-360, -480)

    vtrans = nodes.new("ShaderNodeVectorTransform")
    vtrans.vector_type = "NORMAL"
    vtrans.convert_from = "WORLD"
    vtrans.convert_to = "CAMERA"
    vtrans.location = (-160, -480)
    links.new(geom.outputs["Normal"], vtrans.inputs["Vector"])

    vmul = nodes.new("ShaderNodeVectorMath")
    vmul.operation = "MULTIPLY"
    vmul.location = (40, -480)
    # Invert Z from Blender camera-look (-Z forward) so front-facing normals become +Z = (0.5, 0.5, 1.0)
    vmul.inputs[1].default_value = (0.5, 0.5, -0.5)
    links.new(vtrans.outputs["Vector"], vmul.inputs[0])

    vadd = nodes.new("ShaderNodeVectorMath")
    vadd.operation = "ADD"
    vadd.location = (240, -480)
    vadd.inputs[1].default_value = (0.5, 0.5, 0.5)
    links.new(vmul.outputs["Vector"], vadd.inputs[0])

    aov_norm = nodes.new("ShaderNodeOutputAOV")
    aov_norm.aov_name = "HD2D_Normal"
    aov_norm.location = (480, -480)
    links.new(vadd.outputs["Vector"], aov_norm.inputs["Color"])

    return ng


def setup_compositor(scene: bpy.types.Scene, output_dir: str) -> None:
    if "HD2D_Compositor" in bpy.data.node_groups:
        bpy.data.node_groups.remove(bpy.data.node_groups["HD2D_Compositor"])

    comp = bpy.data.node_groups.new("HD2D_Compositor", "CompositorNodeTree")
    scene.compositing_node_group = comp
    scene.use_nodes = True

    rl = comp.nodes.new("CompositorNodeRLayers")
    rl.location = (-300, 0)

    fo = comp.nodes.new("CompositorNodeOutputFile")
    fo.location = (180, 0)
    fo.directory = output_dir
    fo.file_name = ""
    fo.format.media_type = "IMAGE"
    fo.format.file_format = "PNG"
    fo.format.color_mode = "RGBA"
    fo.format.color_depth = "8"
    fo.format.compression = 15
    fo.format.color_management = "OVERRIDE"
    fo.format.view_settings.view_transform = "Standard"
    fo.format.view_settings.look = "None"
    fo.save_as_render = True

    fo.file_output_items.clear()
    fo.file_output_items.new("RGBA", "albedo")
    fo.file_output_items.new("RGBA", "emissive")
    fo.file_output_items.new("RGBA", "normal")

    comp.links.new(rl.outputs["Image"], fo.inputs["albedo"])
    comp.links.new(rl.outputs["HD2D_Emissive"], fo.inputs["emissive"])
    comp.links.new(rl.outputs["HD2D_Normal"], fo.inputs["normal"])


def create_material_using_toon(
    name: str,
    deep_shadow,
    mid_shadow,
    base_color,
    highlight,
    rim_color=(0.65, 0.80, 1.0, 1.0),
    rim_strength=0.45,
    emissive_color=(0.0, 0.0, 0.0, 1.0),
    is_emissive=0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    grp = nt.nodes.new("ShaderNodeGroup")
    grp.node_tree = bpy.data.node_groups["HD2D_ToonShader"]
    grp.inputs["Deep Shadow"].default_value = deep_shadow
    grp.inputs["Mid Shadow"].default_value = mid_shadow
    grp.inputs["Base Color"].default_value = base_color
    grp.inputs["Highlight"].default_value = highlight
    grp.inputs["Rim Color"].default_value = rim_color
    grp.inputs["Rim Strength"].default_value = rim_strength
    grp.inputs["Emissive Color"].default_value = emissive_color
    grp.inputs["Is Emissive"].default_value = is_emissive

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (300, 0)
    nt.links.new(grp.outputs["Shader"], out.inputs["Surface"])
    return mat


def run_smoke_test(scene: bpy.types.Scene) -> None:
    if os.path.exists(SMOKE_TMP_DIR):
        shutil.rmtree(SMOKE_TMP_DIR)
    os.makedirs(SMOKE_TMP_DIR, exist_ok=True)

    fo = next(n for n in scene.compositing_node_group.nodes if n.bl_idname == "CompositorNodeOutputFile")
    fo.directory = SMOKE_TMP_DIR + os.sep

    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.85, location=(0.0, 0.0, 0.85))
    sphere = bpy.context.active_object
    sphere.name = "_SmokeTestSphere"

    mat_armor = create_material_using_toon(
        "_SmokeArmor",
        deep_shadow=(0.08, 0.10, 0.24, 1.0),
        mid_shadow=(0.20, 0.24, 0.42, 1.0),
        base_color=(0.45, 0.50, 0.68, 1.0),
        highlight=(0.88, 0.90, 0.95, 1.0),
        rim_color=(0.65, 0.82, 1.0, 1.0),
        rim_strength=0.45,
    )
    mat_glow = create_material_using_toon(
        "_SmokeGlow",
        deep_shadow=(0.4, 0.1, 0.0, 1.0),
        mid_shadow=(0.7, 0.3, 0.0, 1.0),
        base_color=(1.0, 0.7, 0.1, 1.0),
        highlight=(1.0, 0.95, 0.5, 1.0),
        emissive_color=(1.0, 0.72, 0.15, 1.0),
        is_emissive=1.0,
    )
    sphere.data.materials.append(mat_armor)
    sphere.data.materials.append(mat_glow)
    for i, p in enumerate(sphere.data.polygons):
        p.material_index = 1 if i % 7 == 0 else 0

    scene.frame_set(1)
    scene.render.filepath = os.path.join(SMOKE_TMP_DIR, "direct_preview.png")
    bpy.ops.render.render(write_still=False)

    files = sorted(os.listdir(SMOKE_TMP_DIR))
    print("SMOKE_FILES:", files)
    assert any("albedo" in f for f in files), f"Missing albedo AOV file in {files}"
    assert any("emissive" in f for f in files), f"Missing emissive AOV file in {files}"
    assert any("normal" in f for f in files), f"Missing normal AOV file in {files}"

    # Remove smoke geometry/materials and restore relative //_tmp_render/
    bpy.data.objects.remove(sphere, do_unlink=True)
    for m in (mat_armor, mat_glow):
        bpy.data.materials.remove(m)
    fo.directory = "//_tmp_render/"
    scene.render.filepath = "//_tmp_render/frame_"
    shutil.rmtree(SMOKE_TMP_DIR, ignore_errors=True)


def main() -> None:
    os.makedirs(os.path.dirname(TEMPLATE_PATH), exist_ok=True)
    clear_scene()
    scene = bpy.context.scene
    configure_render_and_color(scene)
    ensure_aovs(bpy.context.view_layer)
    setup_camera_and_lights(scene)
    build_toon_node_group()
    setup_compositor(scene, "//_tmp_render/")

    # Create sample reference material stored as unused asset inside template for rapid linking
    sample = create_material_using_toon(
        "HD2D_ToonMaterial_Default",
        deep_shadow=(0.08, 0.10, 0.22, 1.0),
        mid_shadow=(0.21, 0.25, 0.40, 1.0),
        base_color=(0.46, 0.50, 0.64, 1.0),
        highlight=(0.88, 0.86, 0.78, 1.0),
    )
    sample.use_fake_user = True
    bpy.data.node_groups["HD2D_ToonShader"].use_fake_user = True

    run_smoke_test(scene)

    bpy.ops.wm.save_as_mainfile(filepath=TEMPLATE_PATH)
    print("TEMPLATE_SAVED:", TEMPLATE_PATH)


if __name__ == "__main__":
    main()
