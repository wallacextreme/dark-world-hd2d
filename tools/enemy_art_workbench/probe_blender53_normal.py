"""Minimal Blender 5.3 API & Camera-Space Normal Map Calibration Probe (v5.1 §2, §6).

Opens hd2d_enemy_studio.blend, verifies Blender 5.3 Compositor/Action/GLTF APIs,
renders a calibration UV sphere, asserts hemisphere normal directions & unit vectors,
and verifies GLB export cleanly.
"""

import math
import os
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
TEMPLATE_BLEND = os.path.join(ROOT, "assets", "3d", "templates", "hd2d_enemy_studio.blend")
OUT_DIR = os.path.join(ROOT, "tools", "enemy_art_workbench", "_tmp_aov", "_probe_sphere")


def run_blender_probe() -> None:
    import bpy
    import bmesh
    from mathutils import Euler, Vector

    if os.path.exists(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    os.makedirs(OUT_DIR, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=TEMPLATE_BLEND)
    scene = bpy.context.scene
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

    comp = scene.compositing_node_group
    assert comp is not None, "Missing scene.compositing_node_group in template"
    fo = next((n for n in comp.nodes if n.bl_idname == "CompositorNodeOutputFile"), None)
    assert fo is not None, "Missing CompositorNodeOutputFile in template"
    fo.directory = OUT_DIR + os.sep
    fo.file_name = ""
    fo.format.media_type = "IMAGE"
    fo.format.file_format = "PNG"
    fo.format.color_mode = "RGBA"
    fo.format.color_depth = "8"
    fo.format.color_management = "OVERRIDE"
    fo.format.view_settings.view_transform = "Standard"
    fo.format.view_settings.look = "None"
    fo.save_as_render = True
    item_names = [it.name for it in fo.file_output_items]
    assert set(["albedo", "emissive", "normal"]).issubset(set(item_names)), f"Unexpected file_output_items: {item_names}"

    vl = bpy.context.view_layer
    aov_names = {a.name for a in vl.aovs}
    assert {"HD2D_Emissive", "HD2D_Normal"}.issubset(aov_names), f"Missing AOVs: {aov_names}"

    cam = scene.camera
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 3.2
    rot = Euler((math.radians(72.0), 0.0, math.radians(-22.0)), "XYZ")
    cam.rotation_euler = rot
    look_dir = (rot.to_matrix() @ Vector((0.0, 0.0, -1.0))).normalized()
    center = Vector((0.0, 0.0, 1.5))
    cam.location = center - look_dir * 12.0

    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1.1)
    mesh = bpy.data.meshes.new("ProbeSphereMesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    sphere = bpy.data.objects.new("ProbeSphere", mesh)
    sphere.location = center
    scene.collection.objects.link(sphere)

    mat = bpy.data.materials.new("ProbeToonMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    grp = nt.nodes.new("ShaderNodeGroup")
    grp.node_tree = bpy.data.node_groups["HD2D_ToonShader"]
    grp.inputs["Is Emissive"].default_value = 0.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(grp.outputs["Shader"], out.inputs["Surface"])
    sphere.data.materials.append(mat)

    sphere.rotation_mode = "XYZ"
    sphere.keyframe_insert("location", frame=1)
    sphere.keyframe_insert("rotation_euler", frame=1)
    act = sphere.animation_data.action
    fc_count = 0
    for layer in getattr(act, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []):
                for fc in bag.fcurves:
                    fc_count += 1
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"
    assert fc_count >= 6, f"Expected layered fcurves >= 6, got {fc_count}"

    scene.frame_start = 1
    scene.frame_end = 1
    scene.frame_set(1)
    scene.render.filepath = os.path.join(OUT_DIR, "_beauty_")
    bpy.ops.render.render(animation=True)

    probe_glb = os.path.join(OUT_DIR, "probe_sphere.glb")
    bpy.ops.object.select_all(action="DESELECT")
    sphere.select_set(True)
    bpy.ops.export_scene.gltf(filepath=probe_glb, export_format="GLB", use_selection=True, export_animations=True)
    glb_bytes = os.path.getsize(probe_glb)
    assert os.path.isfile(probe_glb) and glb_bytes > 500, "Probe GLB export failed"
    print(f"PROBE_BLENDER_STAGE_OK items={item_names} aovs={sorted(aov_names)} fcurves={fc_count} glb_bytes={glb_bytes}")

    res = subprocess.run(["python", os.path.abspath(__file__), "--analyze-only"], check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Probe analysis failed with exit code {res.returncode}")


def analyze_probe() -> None:
    import numpy as np
    from PIL import Image

    p_alb = os.path.join(OUT_DIR, "albedo0001.png")
    p_emi = os.path.join(OUT_DIR, "emissive0001.png")
    p_nrm = os.path.join(OUT_DIR, "normal0001.png")
    assert all(os.path.isfile(p) for p in (p_alb, p_emi, p_nrm)), f"Missing probe outputs in {os.listdir(OUT_DIR)}"

    arr_alb = np.array(Image.open(p_alb).convert("RGBA"), dtype=np.uint8)
    arr_nrm = np.array(Image.open(p_nrm).convert("RGBA"), dtype=np.uint8)
    mask = arr_alb[:, :, 3] >= 140
    assert np.sum(mask) > 5000, f"Sphere mask too small: {np.sum(mask)}"

    nrm_srgb = arr_nrm[:, :, :3].astype(np.float32) / 255.0
    nrm_lin = np.where(nrm_srgb <= 0.04045, nrm_srgb / 12.92, np.power((nrm_srgb + 0.055) / 1.055, 2.4))
    vec = nrm_lin * 2.0 - 1.0
    norms = np.linalg.norm(vec[mask], axis=1)

    h, w = mask.shape
    ys, xs = np.mgrid[0:h, 0:w]
    cx, cy = w * 0.5, h * 0.5

    right_m = mask & (xs > cx + 20)
    left_m = mask & (xs < cx - 20)
    top_m = mask & (ys < cy - 20)
    bot_m = mask & (ys > cy + 20)
    center_m = mask & (np.abs(xs - cx) < 20) & (np.abs(ys - cy) < 20)

    nx_right = float(vec[right_m, 0].mean())
    nx_left = float(vec[left_m, 0].mean())
    ny_top = float(vec[top_m, 1].mean())
    ny_bot = float(vec[bot_m, 1].mean())
    nz_center = float(vec[center_m, 2].mean())
    mean_len = float(norms.mean())

    print(
        f"PROBE_NORMAL_METRICS nx_left={nx_left:.3f} nx_right={nx_right:.3f} "
        f"ny_top={ny_top:.3f} ny_bot={ny_bot:.3f} nz_center={nz_center:.3f} mean_vec_len={mean_len:.3f}"
    )

    assert nx_right > 0.25 and nx_left < -0.25, f"X normal polarity unexpected: left={nx_left}, right={nx_right}"
    assert ny_top > 0.25 and ny_bot < -0.25, f"Y normal polarity unexpected: top={ny_top}, bot={ny_bot}"
    assert nz_center > 0.55, f"Z normal polarity unexpected: center={nz_center}"
    assert abs(mean_len - 1.0) <= 0.08, f"Vector length out of range: {mean_len}"

    shutil.rmtree(OUT_DIR, ignore_errors=True)
    print("PROBE_CLEANUP_OK")


if __name__ == "__main__":
    if "--analyze-only" in sys.argv:
        analyze_probe()
    else:
        run_blender_probe()
