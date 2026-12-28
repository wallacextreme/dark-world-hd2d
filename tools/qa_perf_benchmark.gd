extends Node3D

const MAIN_WORLD_SCENE: PackedScene = preload("res://scenes/world/MainWorld.tscn")
const RUINS_SCENE: PackedScene = preload("res://scenes/world/MagitekRuins.tscn")

var _mode: String = "before"


func _ready() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--mode="):
			_mode = arg.replace("--mode=", "").strip_edges().to_lower()
	call_deferred("_run_benchmark")


func _percentile(sorted_vals: Array[float], p: float) -> float:
	if sorted_vals.is_empty():
		return 0.0
	var idx: float = clampf(p, 0.0, 1.0) * float(sorted_vals.size() - 1)
	var lo: int = int(floor(idx))
	var hi: int = int(ceil(idx))
	if lo == hi:
		return sorted_vals[lo]
	var frac: float = idx - float(lo)
	return lerpf(sorted_vals[lo], sorted_vals[hi], frac)


func _median(sorted_vals: Array[float]) -> float:
	return _percentile(sorted_vals, 0.5)


func _mean(vals: Array[float]) -> float:
	if vals.is_empty():
		return 0.0
	var s: float = 0.0
	for v: float in vals:
		s += v
	return s / float(vals.size())


func _count_scene_stats(root_node: Node) -> Dictionary:
	var dir_lights: int = 0
	var dir_shadow: int = 0
	var omni_lights: int = 0
	var omni_shadow: int = 0
	var gpu_particles: int = 0
	var total_particle_budget: int = 0
	var decals: int = 0
	var meshes: int = 0
	var multimeshes: int = 0

	var stack: Array[Node] = [root_node]
	while not stack.is_empty():
		var cur: Node = stack.pop_back()
		if cur is Node3D and not (cur as Node3D).is_visible_in_tree():
			continue
		if cur is DirectionalLight3D:
			dir_lights += 1
			if (cur as DirectionalLight3D).shadow_enabled:
				dir_shadow += 1
		elif cur is OmniLight3D:
			omni_lights += 1
			if (cur as OmniLight3D).shadow_enabled:
				omni_shadow += 1
		elif cur is GPUParticles3D:
			gpu_particles += 1
			total_particle_budget += (cur as GPUParticles3D).amount
		elif cur is Decal:
			decals += 1
		elif cur is MultiMeshInstance3D:
			multimeshes += 1
		elif cur is MeshInstance3D:
			meshes += 1
		for ch: Node in cur.get_children():
			stack.append(ch)
	return {
		"dir_lights": dir_lights,
		"dir_shadow": dir_shadow,
		"omni_lights": omni_lights,
		"omni_shadow": omni_shadow,
		"gpu_particles": gpu_particles,
		"particle_budget": total_particle_budget,
		"decals": decals,
		"mesh_instances": meshes,
		"multimesh_instances": multimeshes,
	}


func _sample_frames(frame_count: int, warmup_frames: int) -> Dictionary:
	var vp_rid: RID = get_viewport().get_viewport_rid()
	for _w: int in range(warmup_frames):
		await get_tree().process_frame

	var frame_ms: Array[float] = []
	var cpu_r_ms: Array[float] = []
	var gpu_r_ms: Array[float] = []
	var proc_ms: Array[float] = []
	var phys_ms: Array[float] = []

	var prev_us: int = Time.get_ticks_usec()
	for _i: int in range(frame_count):
		await get_tree().process_frame
		var now_us: int = Time.get_ticks_usec()
		frame_ms.append(float(now_us - prev_us) / 1000.0)
		prev_us = now_us
		cpu_r_ms.append(RenderingServer.viewport_get_measured_render_time_cpu(vp_rid))
		gpu_r_ms.append(RenderingServer.viewport_get_measured_render_time_gpu(vp_rid))
		proc_ms.append(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0)
		phys_ms.append(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0)

	var draw_calls: int = int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	var objects_drawn: int = int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME))
	var primitives_drawn: int = int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	var vram_mb: float = float(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)) / 1048576.0
	var tex_mb: float = float(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)) / 1048576.0
	var buf_mb: float = float(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED)) / 1048576.0
	var static_ram_mb: float = float(OS.get_static_memory_usage()) / 1048576.0

	var sorted_ms: Array[float] = frame_ms.duplicate()
	sorted_ms.sort()
	var med_ms: float = _median(sorted_ms)
	var avg_ms: float = _mean(frame_ms)
	var p95_ms: float = _percentile(sorted_ms, 0.95)
	var p99_ms: float = _percentile(sorted_ms, 0.99)
	var max_ms: float = sorted_ms[sorted_ms.size() - 1] if not sorted_ms.is_empty() else 0.0

	return {
		"samples": frame_count,
		"median_frame_ms": snappedf(med_ms, 0.01),
		"avg_frame_ms": snappedf(avg_ms, 0.01),
		"p95_frame_ms": snappedf(p95_ms, 0.01),
		"p99_frame_ms": snappedf(p99_ms, 0.01),
		"max_frame_ms": snappedf(max_ms, 0.01),
		"median_fps": snappedf(1000.0 / maxf(0.001, med_ms), 0.01),
		"avg_fps": snappedf(1000.0 / maxf(0.001, avg_ms), 0.01),
		"min_fps": snappedf(1000.0 / maxf(0.001, max_ms), 0.01),
		"fps_1pct_low": snappedf(1000.0 / maxf(0.001, p99_ms), 0.01),
		"avg_cpu_render_ms": snappedf(_mean(cpu_r_ms), 0.01),
		"avg_gpu_render_ms": snappedf(_mean(gpu_r_ms), 0.01),
		"script_process_ms": snappedf(_mean(proc_ms), 0.02),
		"script_physics_ms": snappedf(_mean(phys_ms), 0.02),
		"draw_calls": draw_calls,
		"objects_drawn": objects_drawn,
		"primitives_drawn": primitives_drawn,
		"video_mem_mb": snappedf(vram_mb, 0.1),
		"texture_mem_mb": snappedf(tex_mb, 0.1),
		"buffer_mem_mb": snappedf(buf_mb, 0.1),
		"static_ram_mb": snappedf(static_ram_mb, 0.1),
		"_raw_ms": frame_ms,
		"_raw_cpu_ms": cpu_r_ms,
		"_raw_gpu_ms": gpu_r_ms,
	}


func _benchmark_repeated(runs: int, frames_per_run: int, warmup_frames: int, scene_root: Node) -> Dictionary:
	var all_ms: Array[float] = []
	var all_cpu: Array[float] = []
	var all_gpu: Array[float] = []
	var run_medians: Array[float] = []
	var last_snap: Dictionary = {}

	for r: int in range(runs):
		var w: int = warmup_frames if r == 0 else 4
		var res: Dictionary = await _sample_frames(frames_per_run, w)
		run_medians.append(float(res["median_frame_ms"]))
		for v: Variant in (res["_raw_ms"] as Array):
			all_ms.append(float(v))
		for v: Variant in (res["_raw_cpu_ms"] as Array):
			all_cpu.append(float(v))
		for v: Variant in (res["_raw_gpu_ms"] as Array):
			all_gpu.append(float(v))
		last_snap = res

	all_ms.sort()
	var med_ms: float = _median(all_ms)
	var avg_ms: float = _mean(all_ms)
	var p95_ms: float = _percentile(all_ms, 0.95)
	var p99_ms: float = _percentile(all_ms, 0.99)
	var max_ms: float = all_ms[all_ms.size() - 1] if not all_ms.is_empty() else 0.0

	var out: Dictionary = {
		"runs": runs,
		"total_frames": all_ms.size(),
		"run_medians_ms": run_medians,
		"median_frame_ms": snappedf(med_ms, 0.01),
		"avg_frame_ms": snappedf(avg_ms, 0.01),
		"p95_frame_ms": snappedf(p95_ms, 0.01),
		"p99_frame_ms": snappedf(p99_ms, 0.01),
		"median_fps": snappedf(1000.0 / maxf(0.001, med_ms), 0.01),
		"avg_fps": snappedf(1000.0 / maxf(0.001, avg_ms), 0.01),
		"min_fps": snappedf(1000.0 / maxf(0.001, max_ms), 0.01),
		"fps_1pct_low": snappedf(1000.0 / maxf(0.001, p99_ms), 0.01),
		"avg_cpu_render_ms": snappedf(_mean(all_cpu), 0.01),
		"avg_gpu_render_ms": snappedf(_mean(all_gpu), 0.01),
		"script_process_ms": last_snap.get("script_process_ms", 0.0),
		"script_physics_ms": last_snap.get("script_physics_ms", 0.0),
		"draw_calls": last_snap.get("draw_calls", 0),
		"objects_drawn": last_snap.get("objects_drawn", 0),
		"primitives_drawn": last_snap.get("primitives_drawn", 0),
		"video_mem_mb": last_snap.get("video_mem_mb", 0.0),
		"texture_mem_mb": last_snap.get("texture_mem_mb", 0.0),
		"buffer_mem_mb": last_snap.get("buffer_mem_mb", 0.0),
		"static_ram_mb": last_snap.get("static_ram_mb", 0.0),
		"scene_stats": _count_scene_stats(scene_root),
	}
	return out


func _capture_visual_metrics(out_path: String) -> Dictionary:
	# Always run AFTER timing completes so image readback never pollutes FPS
	for _i: int in range(3):
		await get_tree().process_frame
	var vp_img: Image = get_viewport().get_texture().get_image()
	vp_img.save_png(ProjectSettings.globalize_path(out_path))
	var w: int = vp_img.get_width()
	var h: int = vp_img.get_height()
	var step: int = 2
	var sampled: int = 0
	var blown: int = 0
	var sum_r: float = 0.0
	var sum_g: float = 0.0
	var sum_b: float = 0.0
	var sum_lum: float = 0.0
	for py: int in range(0, h, step):
		for px: int in range(0, w, step):
			sampled += 1
			var c: Color = vp_img.get_pixel(px, py)
			sum_r += c.r
			sum_g += c.g
			sum_b += c.b
			sum_lum += 0.299 * c.r + 0.587 * c.g + 0.114 * c.b
			if c.r > (250.0 / 255.0) and c.g > (250.0 / 255.0) and c.b > (250.0 / 255.0):
				blown += 1
	var denom: float = float(maxi(1, sampled))
	var mr: float = (sum_r / denom) * 255.0
	var mg: float = (sum_g / denom) * 255.0
	var mb: float = (sum_b / denom) * 255.0
	return {
		"file": out_path.get_file(),
		"width": w,
		"height": h,
		"white_blowout_pct": snappedf((float(blown) / denom) * 100.0, 0.001),
		"blue_ratio": snappedf(mb / maxf(1.0, (mr + mg) * 0.5), 0.001),
		"lum_mean": snappedf((sum_lum / denom) * 255.0, 0.1),
		"mean_r": snappedf(mr, 0.1),
		"mean_g": snappedf(mg, 0.1),
		"mean_b": snappedf(mb, 0.1),
	}


func _benchmark_action(
	action_key: String,
	runs: int,
	frames_per_run: int,
	trigger_fn: Callable,
	cleanup_fn: Callable,
	shot_path: String
) -> Dictionary:
	var all_ms: Array[float] = []
	var all_cpu: Array[float] = []
	var all_gpu: Array[float] = []
	var run_medians: Array[float] = []
	var peak_dc: int = 0
	var peak_obj: int = 0
	var peak_prim: int = 0
	var last_snap: Dictionary = {}

	for r: int in range(runs):
		trigger_fn.call()
		var res: Dictionary = await _sample_frames(frames_per_run, 1)
		run_medians.append(float(res["median_frame_ms"]))
		peak_dc = maxi(peak_dc, int(res["draw_calls"]))
		peak_obj = maxi(peak_obj, int(res["objects_drawn"]))
		peak_prim = maxi(peak_prim, int(res["primitives_drawn"]))
		for v: Variant in (res["_raw_ms"] as Array):
			all_ms.append(float(v))
		for v: Variant in (res["_raw_cpu_ms"] as Array):
			all_cpu.append(float(v))
		for v: Variant in (res["_raw_gpu_ms"] as Array):
			all_gpu.append(float(v))
		last_snap = res
		cleanup_fn.call()
		for _c: int in range(10):
			await get_tree().process_frame

	all_ms.sort()
	var med_ms: float = _median(all_ms)
	var avg_ms: float = _mean(all_ms)
	var p95_ms: float = _percentile(all_ms, 0.95)
	var p99_ms: float = _percentile(all_ms, 0.99)
	var max_ms: float = all_ms[all_ms.size() - 1] if not all_ms.is_empty() else 0.0

	# Separate peak visual capture outside timing
	trigger_fn.call()
	for _p: int in range(2):
		await get_tree().process_frame
	var vis: Dictionary = await _capture_visual_metrics(shot_path)
	cleanup_fn.call()
	for _c: int in range(10):
		await get_tree().process_frame

	var out: Dictionary = {
		"action": action_key,
		"runs": runs,
		"total_frames": all_ms.size(),
		"run_medians_ms": run_medians,
		"median_frame_ms": snappedf(med_ms, 0.01),
		"avg_frame_ms": snappedf(avg_ms, 0.01),
		"p95_frame_ms": snappedf(p95_ms, 0.01),
		"p99_frame_ms": snappedf(p99_ms, 0.01),
		"median_fps": snappedf(1000.0 / maxf(0.001, med_ms), 0.01),
		"avg_fps": snappedf(1000.0 / maxf(0.001, avg_ms), 0.01),
		"min_fps": snappedf(1000.0 / maxf(0.001, max_ms), 0.01),
		"fps_1pct_low": snappedf(1000.0 / maxf(0.001, p99_ms), 0.01),
		"avg_cpu_render_ms": snappedf(_mean(all_cpu), 0.01),
		"avg_gpu_render_ms": snappedf(_mean(all_gpu), 0.01),
		"draw_calls": peak_dc,
		"objects_drawn": peak_obj,
		"primitives_drawn": peak_prim,
		"video_mem_mb": last_snap.get("video_mem_mb", 0.0),
		"texture_mem_mb": last_snap.get("texture_mem_mb", 0.0),
		"buffer_mem_mb": last_snap.get("buffer_mem_mb", 0.0),
		"static_ram_mb": last_snap.get("static_ram_mb", 0.0),
		"visual": vis,
	}
	return out


func _wait_for_battle_ready(bm: BattleManager) -> void:
	var g: int = 0
	while GameManager.current_state != GameManager.GameState.BATTLE and g < 360:
		await get_tree().process_frame
		g += 1
	var g2: int = 0
	while not bm._waiting_for_player_input and g2 < 360:
		await get_tree().process_frame
		g2 += 1
	for _i: int in range(12):
		await get_tree().process_frame


func _make_meta() -> Dictionary:
	return {
		"mode": _mode,
		"renderer": str(RenderingServer.get_current_rendering_method()),
		"adapter": str(RenderingServer.get_video_adapter_name()),
		"vendor": str(RenderingServer.get_video_adapter_vendor()),
		"driver_version": str(RenderingServer.get_video_adapter_api_version()),
		"os_name": OS.get_name(),
		"cpu_count": OS.get_processor_count(),
		"processor_name": OS.get_processor_name(),
		"vsync_mode": DisplayServer.window_get_vsync_mode(),
		"window_mode": DisplayServer.window_get_mode(),
		"window_size": [DisplayServer.window_get_size().x, DisplayServer.window_get_size().y],
		"viewport_size": [get_viewport().size.x, get_viewport().size.y],
		"scaling_3d_scale": snappedf(get_viewport().scaling_3d_scale, 0.01),
		"max_fps_cap": Engine.max_fps,
		"godot_version": Engine.get_version_info().get("string", ""),
	}


func _run_isolation(world: MainWorld, out_dir: String) -> void:
	var env: Environment = world.world_env.environment
	var sun: DirectionalLight3D = world.sun_light
	var cam: HD2DCamera = world.hd2d_camera
	var sl: Node3D = world.street_lights
	var rain: GPUParticles3D = world.rain_particles
	var dust: GPUParticles3D = world.dust_particles
	var hud: BattleHUD = world.battle_hud
	var water: Node3D = world.get_node_or_null("VillageGeometry/CanalWater") as Node3D
	var post_layer: CanvasLayer = get_tree().root.get_node_or_null("HD2DPostGradeLayer") as CanvasLayer
	if post_layer == null:
		post_layer = SceneTransition.get("_post_grade_layer") as CanvasLayer

	var results: Dictionary = {"meta": _make_meta(), "features": {}}
	var feats: Dictionary = results["features"] as Dictionary

	world.set_quality_preset(true)
	var base: Dictionary = await _sample_frames(60, 30)
	base.erase("_raw_ms")
	base.erase("_raw_cpu_ms")
	base.erase("_raw_gpu_ms")
	base["scene_stats"] = _count_scene_stats(world)
	feats["baseline_ultra"] = base
	print("[ISO] baseline_ultra: ms=%.2f fps=%.2f cpu=%.2f gpu=%.2f dc=%d obj=%d prim=%d" % [
		base["median_frame_ms"], base["median_fps"], base["avg_cpu_render_ms"], base["avg_gpu_render_ms"],
		base["draw_calls"], base["objects_drawn"], base["primitives_drawn"]
	])

	var tests: Array[String] = [
		"no_sdfgi", "no_ssr", "no_ssao", "no_volfog", "no_dof",
		"no_post_grade", "no_omni_shadows", "no_dir_shadows",
		"no_rain_dust", "no_canal_water", "no_hud_process", "no_decals",
		"no_glow", "no_combatant_shadows", "no_street_lights", "no_shadow_all"
	]

	for t: String in tests:
		# Save current state
		var prev_sdfgi: bool = env.sdfgi_enabled
		var prev_ssr: bool = env.ssr_enabled
		var prev_ssao: bool = env.ssao_enabled
		var prev_vfog: bool = env.volumetric_fog_enabled
		var prev_glow: bool = env.glow_enabled
		var prev_dir_sh: bool = sun.shadow_enabled
		var prev_dof_n: bool = false
		var prev_dof_f: bool = false
		var attr: CameraAttributesPractical = cam.attributes as CameraAttributesPractical if cam != null else null
		if attr != null:
			prev_dof_n = attr.dof_blur_near_enabled
			prev_dof_f = attr.dof_blur_far_enabled
		var prev_post_vis: bool = post_layer.visible if post_layer != null else true
		var prev_rain_vis: bool = rain.visible if rain != null else true
		var prev_dust_vis: bool = dust.visible if dust != null else true
		var prev_water_vis: bool = water.visible if water != null else true
		var prev_sl_vis: bool = sl.visible if sl != null else true
		var prev_hud_proc: bool = hud.is_processing() if hud != null else true
		var prev_omni_sh: Dictionary = {}
		var prev_decals: Array[Node3D] = []
		var prev_c_sh: Dictionary = {}

		match t:
			"no_sdfgi": env.sdfgi_enabled = false
			"no_ssr": env.ssr_enabled = false
			"no_ssao": env.ssao_enabled = false
			"no_volfog": env.volumetric_fog_enabled = false
			"no_glow": env.glow_enabled = false
			"no_dof":
				if attr != null:
					attr.dof_blur_near_enabled = false
					attr.dof_blur_far_enabled = false
			"no_post_grade":
				if post_layer != null:
					post_layer.visible = false
			"no_omni_shadows":
				if sl != null:
					for ch: Node in sl.get_children():
						if ch is OmniLight3D and (ch as OmniLight3D).shadow_enabled:
							prev_omni_sh[ch] = true
							(ch as OmniLight3D).shadow_enabled = false
			"no_dir_shadows": sun.shadow_enabled = false
			"no_shadow_all":
				sun.shadow_enabled = false
				if sl != null:
					for ch: Node in sl.get_children():
						if ch is OmniLight3D and (ch as OmniLight3D).shadow_enabled:
							prev_omni_sh[ch] = true
							(ch as OmniLight3D).shadow_enabled = false
			"no_rain_dust":
				if rain != null: rain.visible = false
				if dust != null: dust.visible = false
			"no_canal_water":
				if water != null: water.visible = false
			"no_hud_process":
				if hud != null: hud.set_process(false)
			"no_decals":
				var stack: Array[Node] = [world]
				while not stack.is_empty():
					var n: Node = stack.pop_back()
					if n is Decal and (n as Decal).visible:
						prev_decals.append(n as Decal)
						(n as Decal).visible = false
					for ch: Node in n.get_children():
						stack.append(ch)
			"no_combatant_shadows":
				for c: CombatantNode in (world.battle_manager.heroes + world.battle_manager.enemies):
					if c != null and c.sprite_mesh != null:
						prev_c_sh[c.sprite_mesh] = c.sprite_mesh.cast_shadow
						c.sprite_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			"no_street_lights":
				if sl != null: sl.visible = false

		var s: Dictionary = await _sample_frames(45, 12)
		s.erase("_raw_ms")
		s.erase("_raw_cpu_ms")
		s.erase("_raw_gpu_ms")
		var d_ms: float = float(s["median_frame_ms"]) - float(base["median_frame_ms"])
		var d_gpu: float = float(s["avg_gpu_render_ms"]) - float(base["avg_gpu_render_ms"])
		var d_cpu: float = float(s["avg_cpu_render_ms"]) - float(base["avg_cpu_render_ms"])
		var d_dc: int = int(s["draw_calls"]) - int(base["draw_calls"])
		s["delta_frame_ms"] = snappedf(d_ms, 0.01)
		s["delta_gpu_ms"] = snappedf(d_gpu, 0.01)
		s["delta_cpu_ms"] = snappedf(d_cpu, 0.01)
		s["delta_draw_calls"] = d_dc
		feats[t] = s
		print("[ISO] %-22s: ms=%6.2f (%+6.2f) fps=%5.2f cpu=%5.2f (%+5.2f) gpu=%5.2f (%+5.2f) dc=%d (%+d)" % [
			t, s["median_frame_ms"], d_ms, s["median_fps"], s["avg_cpu_render_ms"], d_cpu, s["avg_gpu_render_ms"], d_gpu, s["draw_calls"], d_dc
		])

		# Restore state
		env.sdfgi_enabled = prev_sdfgi
		env.ssr_enabled = prev_ssr
		env.ssao_enabled = prev_ssao
		env.volumetric_fog_enabled = prev_vfog
		env.glow_enabled = prev_glow
		sun.shadow_enabled = prev_dir_sh
		if attr != null:
			attr.dof_blur_near_enabled = prev_dof_n
			attr.dof_blur_far_enabled = prev_dof_f
		if post_layer != null: post_layer.visible = prev_post_vis
		if rain != null: rain.visible = prev_rain_vis
		if dust != null: dust.visible = prev_dust_vis
		if water != null: water.visible = prev_water_vis
		if sl != null: sl.visible = prev_sl_vis
		if hud != null: hud.set_process(prev_hud_proc)
		for k_obj: Variant in prev_omni_sh.keys():
			if is_instance_valid(k_obj):
				(k_obj as OmniLight3D).shadow_enabled = true
		for d_node: Node3D in prev_decals:
			if is_instance_valid(d_node):
				d_node.visible = true
		for m_obj: Variant in prev_c_sh.keys():
			if is_instance_valid(m_obj):
				(m_obj as MeshInstance3D).cast_shadow = prev_c_sh[m_obj] as GeometryInstance3D.ShadowCastingSetting

	var f: FileAccess = FileAccess.open(ProjectSettings.globalize_path("%s/isolation.json" % out_dir), FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(results, "  ") + "\n")
		f.close()
	print("[ISO] COMPLETE -> %s/isolation.json" % out_dir)


func _run_benchmark() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)

	var out_dir: String = "res://tools/qa_screenshots/perf_%s" % _mode
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out_dir))

	GameManager.reset_for_new_game()
	GameManager.ultra_graphics = true

	var world: MainWorld = MAIN_WORLD_SCENE.instantiate() as MainWorld
	add_child(world)
	for _i: int in range(18):
		await get_tree().process_frame
	if world.player != null:
		world.player.random_encounters_enabled = false

	var bm: BattleManager = world.battle_manager
	var hud: BattleHUD = world.battle_hud

	EventBus.battle_requested.emit()
	await _wait_for_battle_ready(bm)
	bm.set_process(false)

	if _mode == "isolate":
		await _run_isolation(world, out_dir)
		bm._clear_combatants()
		if hud != null: hud.end_battle_ui()
		bm._battle_active = false
		Engine.time_scale = 1.0
		world.queue_free()
		get_tree().quit(0)
		return

	var results: Dictionary = {
		"meta": _make_meta(),
		"scenarios": {},
	}
	var sc: Dictionary = results["scenarios"] as Dictionary
	var prefix: String = _mode

	# --- 1. MainWorld Ultra ---
	world.set_quality_preset(true)
	sc["main_ultra"] = await _benchmark_repeated(5, 40, 30, world)
	sc["main_ultra"]["visual"] = await _capture_visual_metrics("%s/%s_main_ultra.png" % [out_dir, prefix])
	print("[PERF:%s] main_ultra: med_fps=%.2f p95=%.2fms 1%%low=%.2f cpu=%.2f gpu=%.2f dc=%d vram=%.1fMB tex=%.1fMB" % [
		_mode, sc["main_ultra"]["median_fps"], sc["main_ultra"]["p95_frame_ms"], sc["main_ultra"]["fps_1pct_low"],
		sc["main_ultra"]["avg_cpu_render_ms"], sc["main_ultra"]["avg_gpu_render_ms"],
		sc["main_ultra"]["draw_calls"], sc["main_ultra"]["video_mem_mb"], sc["main_ultra"]["texture_mem_mb"]
	])

	# --- 2. MainWorld Leve ---
	world.set_quality_preset(false)
	sc["main_leve"] = await _benchmark_repeated(5, 40, 20, world)
	sc["main_leve"]["visual"] = await _capture_visual_metrics("%s/%s_main_leve.png" % [out_dir, prefix])
	print("[PERF:%s] main_leve : med_fps=%.2f p95=%.2fms 1%%low=%.2f cpu=%.2f gpu=%.2f dc=%d vram=%.1fMB tex=%.1fMB" % [
		_mode, sc["main_leve"]["median_fps"], sc["main_leve"]["p95_frame_ms"], sc["main_leve"]["fps_1pct_low"],
		sc["main_leve"]["avg_cpu_render_ms"], sc["main_leve"]["avg_gpu_render_ms"],
		sc["main_leve"]["draw_calls"], sc["main_leve"]["video_mem_mb"], sc["main_leve"]["texture_mem_mb"]
	])

	# Restore Ultra for action benchmarks
	world.set_quality_preset(true)
	for _i: int in range(15):
		await get_tree().process_frame

	var vael: CombatantNode = bm.heroes[0]
	var lyra: CombatantNode = bm.heroes[1] if bm.heroes.size() > 1 else bm.heroes[0]
	var soldado: CombatantNode = bm.enemies[0]
	var lobo: CombatantNode = bm.enemies[1] if bm.enemies.size() > 1 else bm.enemies[0]

	# --- 3. Physical Attack ---
	sc["physical_attack"] = await _benchmark_action(
		"physical_attack", 5, 18,
		func() -> void:
			soldado.max_hp = 2000
			soldado.current_hp = 2000
			vael.play_anim("attack")
			vael.global_position = vael.home_position.lerp(soldado.home_position, 0.28)
			VFXController.play_effect(world.battle_arena, "spell_slash", vael.get_center_world_pos(), soldado.get_center_world_pos(), 2, {
				"color": Color("#ffba4a"), "play_sfx": false, "duration": 0.95,
			}),
		func() -> void:
			vael.global_position = vael.home_position
			vael.play_anim("idle"),
		"%s/%s_physical_attack.png" % [out_dir, prefix]
	)
	print("[PERF:%s] physical  : med_fps=%.2f p95=%.2fms cpu=%.2f gpu=%.2f dc=%d" % [
		_mode, sc["physical_attack"]["median_fps"], sc["physical_attack"]["p95_frame_ms"],
		sc["physical_attack"]["avg_cpu_render_ms"], sc["physical_attack"]["avg_gpu_render_ms"], sc["physical_attack"]["draw_calls"]
	])

	# --- 4. Magic Spell ---
	sc["magic_spell"] = await _benchmark_action(
		"magic_spell", 5, 18,
		func() -> void:
			lobo.max_hp = 2000
			lobo.current_hp = 2000
			lyra.play_anim("cast")
			VFXController.play_effect(world.battle_arena, "spell_arcane_storm", lyra.get_center_world_pos(), lobo.get_center_world_pos(), 2, {
				"play_sfx": false, "force_shadow": true, "duration": 1.10,
			}),
		func() -> void:
			lyra.play_anim("idle"),
		"%s/%s_magic_spell.png" % [out_dir, prefix]
	)
	print("[PERF:%s] magic     : med_fps=%.2f p95=%.2fms cpu=%.2f gpu=%.2f dc=%d" % [
		_mode, sc["magic_spell"]["median_fps"], sc["magic_spell"]["p95_frame_ms"],
		sc["magic_spell"]["avg_cpu_render_ms"], sc["magic_spell"]["avg_gpu_render_ms"], sc["magic_spell"]["draw_calls"]
	])

	# --- 5. BREAK Shatter ---
	sc["break_shatter"] = await _benchmark_action(
		"break_shatter", 5, 18,
		func() -> void:
			soldado.shields = 0
			soldado.set_broken_state(true)
			var bp: Vector3 = soldado.get_center_world_pos()
			if bm._visual_director != null:
				bm._visual_director.pulse_break_flash()
			VFXController.play_effect(world.battle_arena, "break_shatter", bp, bp, 2, {
				"play_sfx": false, "force_shadow": true, "duration": 1.10,
			})
			if hud != null:
				hud.show_phase_banner("BREAK!", Color("#5ad8ff")),
		func() -> void:
			soldado.set_broken_state(false),
		"%s/%s_break_shatter.png" % [out_dir, prefix]
	)
	print("[PERF:%s] break     : med_fps=%.2f p95=%.2fms cpu=%.2f gpu=%.2f dc=%d" % [
		_mode, sc["break_shatter"]["median_fps"], sc["break_shatter"]["p95_frame_ms"],
		sc["break_shatter"]["avg_cpu_render_ms"], sc["break_shatter"]["avg_gpu_render_ms"], sc["break_shatter"]["draw_calls"]
	])

	# --- 6. Limit Break ---
	var cutin_holder: Dictionary = {"node": null}
	var cutin_sc: PackedScene = load("res://ui/LatentCutIn.tscn") as PackedScene
	sc["limit_break"] = await _benchmark_action(
		"limit_break", 5, 18,
		func() -> void:
			vael.set_rim_aura(2.4, Color("#ff6a3a"))
			if bm._visual_director != null:
				bm._visual_director.set_limit_break_mood(true, Color("#ff6a3a"))
			var cn: LatentCutIn = cutin_sc.instantiate() as LatentCutIn
			bm.add_child(cn)
			cutin_holder["node"] = cn
			cn.play_cutin("vael", vael.combatant_name, "LÂMINAS DA FENDA SOMBRIA", Color("#ff6a3a"))
			VFXController.play_effect(world.battle_arena, "latent_vael", vael.get_center_world_pos(), soldado.get_center_world_pos(), 3, {
				"play_sfx": false, "force_shadow": true, "duration": 1.0,
			}),
		func() -> void:
			vael.set_rim_aura(0.0)
			if bm._visual_director != null:
				bm._visual_director.set_limit_break_mood(false, Color("#ff6a3a"))
			var prev_cn_var: Variant = cutin_holder["node"]
			if prev_cn_var != null and is_instance_valid(prev_cn_var):
				(prev_cn_var as Node).queue_free()
			cutin_holder["node"] = null,
		"%s/%s_limit_break.png" % [out_dir, prefix]
	)
	print("[PERF:%s] limit_brk : med_fps=%.2f p95=%.2fms cpu=%.2f gpu=%.2f dc=%d" % [
		_mode, sc["limit_break"]["median_fps"], sc["limit_break"]["p95_frame_ms"],
		sc["limit_break"]["avg_cpu_render_ms"], sc["limit_break"]["avg_gpu_render_ms"], sc["limit_break"]["draw_calls"]
	])

	# Clean exit from MainWorld
	bm._clear_combatants()
	if hud != null: hud.end_battle_ui()
	bm._battle_active = false
	Engine.time_scale = 1.0
	world.queue_free()
	for _i: int in range(10):
		await get_tree().process_frame

	# --- 7. MagitekRuins Boss Colosso ---
	GameManager.reset_for_new_game()
	GameManager.ultra_graphics = true
	GameManager.set_state(GameManager.GameState.EXPLORATION)

	var ruins: MagitekRuins = RUINS_SCENE.instantiate() as MagitekRuins
	add_child(ruins)
	for _i: int in range(18):
		await get_tree().process_frame
	if ruins.player != null:
		ruins.player.random_encounters_enabled = false

	var rbm: BattleManager = ruins.battle_manager
	rbm.start_boss_battle()
	await _wait_for_battle_ready(rbm)
	rbm.set_process(false)
	ruins.set_quality_preset(true)

	sc["boss_colosso"] = await _benchmark_repeated(5, 40, 25, ruins)
	sc["boss_colosso"]["visual"] = await _capture_visual_metrics("%s/%s_boss_colosso.png" % [out_dir, prefix])
	print("[PERF:%s] boss_ultra: med_fps=%.2f p95=%.2fms 1%%low=%.2f cpu=%.2f gpu=%.2f dc=%d vram=%.1fMB tex=%.1fMB" % [
		_mode, sc["boss_colosso"]["median_fps"], sc["boss_colosso"]["p95_frame_ms"], sc["boss_colosso"]["fps_1pct_low"],
		sc["boss_colosso"]["avg_cpu_render_ms"], sc["boss_colosso"]["avg_gpu_render_ms"],
		sc["boss_colosso"]["draw_calls"], sc["boss_colosso"]["video_mem_mb"], sc["boss_colosso"]["texture_mem_mb"]
	])

	var json_name: String = "metrics_%s.json" % _mode
	var f: FileAccess = FileAccess.open(ProjectSettings.globalize_path("%s/%s" % [out_dir, json_name]), FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(results, "  ") + "\n")
		f.close()

	Engine.time_scale = 1.0
	rbm._clear_combatants()
	if rbm._hud != null: rbm._hud.end_battle_ui()
	ruins.queue_free()
	print("[PERF:%s] COMPLETE -> %s/%s" % [_mode, out_dir, json_name])
	get_tree().quit(0)
