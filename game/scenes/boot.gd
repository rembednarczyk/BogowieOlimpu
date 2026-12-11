# Boot scene: smoke test of the whole chain (core -> GDExtension -> Mobile renderer) on a demo city.
# Placeholder visuals only (boxes and capsules); real presentation modules come in E1-E9 (docs/SILNIK.md).
# 1 tile = 1 m (docs/ASSETY.md). Tile (x, y) maps to world (x + 0.5, 0, y + 0.5).
extends Node3D

const TICKS_PER_DAY := 51  # core/include/bo/core/time.h
var ticks_per_second := 60.0  # presentation speed; the simulation itself is tick based (harness: speed=)
const TERRAIN_COLORS := {
	"grassland": Color(0.55, 0.62, 0.35), "meadow": Color(0.62, 0.72, 0.30), "forest": Color(0.22, 0.40, 0.20),
	"marsh": Color(0.40, 0.46, 0.36), "beach": Color(0.86, 0.80, 0.58), "rock": Color(0.50, 0.48, 0.45),
	"water": Color(0.22, 0.42, 0.66),
}
const ROAD_COLOR := Color(0.72, 0.64, 0.50)
const ROADBLOCK_COLOR := Color(0.70, 0.30, 0.20)
const BUILDING_COLORS := {
	"hippodrome": Color(0.7, 0.55, 0.35),
	"fountain": Color(0.55, 0.75, 0.95), "maintenance_office": Color(0.85, 0.70, 0.45),
	"watchpost": Color(0.80, 0.45, 0.40), "gymnasium": Color(0.92, 0.90, 0.85),
	"common_agora": Color(0.80, 0.78, 0.72), "boulevard": Color(0.35, 0.60, 0.30), "avenue": Color(0.35, 0.60, 0.30),
	"food_vendor_stall": Color(0.95, 0.80, 0.30), "oil_vendor_stall": Color(0.70, 0.75, 0.25),
	"wine_vendor_stall": Color(0.60, 0.20, 0.45), "common_housing": Color(0.85, 0.72, 0.55),
	"fleece_vendor_stall": Color(0.95, 0.95, 0.90), "carrot_farm": Color(0.90, 0.55, 0.20),
	"onion_farm": Color(0.85, 0.80, 0.55), "carding_shed": Color(0.75, 0.65, 0.50), "granary": Color(0.80, 0.70, 0.40),
	"storehouse": Color(0.55, 0.45, 0.35), "sheep": Color(1.0, 1.0, 1.0), "ruins": Color(0.35, 0.33, 0.30),
	"infirmary": Color(0.95, 0.95, 0.98), "trading_post": Color(0.55, 0.40, 0.60),
	"horse_ranch": Color(0.60, 0.42, 0.25), "palace": Color(0.93, 0.88, 0.70),
	"sanctuary_dionysus": Color(0.75, 0.55, 0.85), "artisans_guild": Color(0.65, 0.50, 0.45),
	"wall": Color(0.62, 0.60, 0.55), "tower": Color(0.55, 0.53, 0.50), "gatehouse": Color(0.58, 0.56, 0.52),
	"sanctuary_hermes": Color(0.70, 0.80, 0.95), "sanctuary_athena": Color(0.85, 0.85, 0.60),
	"heros_hall": Color(0.95, 0.75, 0.35), "elite_housing": Color(0.95, 0.85, 0.70), "college": Color(0.80, 0.80, 0.95),
	"podium": Color(0.70, 0.70, 0.90), "drama_school": Color(0.85, 0.60, 0.75), "theater": Color(0.90, 0.65, 0.80), "stadium": Color(0.88, 0.78, 0.55), "bibliotheke": Color(0.62, 0.82, 0.84), "university": Color(0.55, 0.78, 0.82), "laboratory": Color(0.60, 0.74, 0.78), "inventors_workshop": Color(0.64, 0.76, 0.74), "museum": Color(0.70, 0.80, 0.86),
	"tax_office": Color(0.85, 0.80, 0.30), "timber_mill": Color(0.45, 0.32, 0.20), "foundry": Color(0.70, 0.40, 0.25),
	"mint": Color(0.80, 0.80, 0.82), "masonry_shop": Color(0.85, 0.85, 0.80), "sculpture_studio": Color(0.90, 0.90, 0.88),
	"armory": Color(0.45, 0.45, 0.50), "olive_press": Color(0.55, 0.60, 0.25), "winery": Color(0.50, 0.20, 0.35),
	"growers_lodge": Color(0.50, 0.60, 0.30), "olive_tree": Color(0.40, 0.55, 0.25), "grapevine": Color(0.45, 0.25, 0.45),
	"dairy": Color(0.95, 0.92, 0.80), "goat": Color(0.85, 0.80, 0.70), "corral": Color(0.70, 0.55, 0.35),
	"cattle": Color(0.55, 0.35, 0.22), "wheat_farm": Color(0.90, 0.80, 0.35),
	"fishery": Color(0.40, 0.55, 0.70), "urchin_quay": Color(0.45, 0.35, 0.55), "pier": Color(0.50, 0.40, 0.30),
	"trireme_wharf": Color(0.40, 0.35, 0.30), "flower_garden": Color(0.60, 0.80, 0.40), "gazebo": Color(0.85, 0.85, 0.75),
	"column": Color(0.92, 0.92, 0.90), "boar_hunters_lodge": Color(0.45, 0.30, 0.25), "hunting_lodge": Color(0.50, 0.40, 0.30),
}
const CROSSWALK_COLOR := Color(0.85, 0.75, 0.55)
const FLAT_BUILDINGS := {"common_agora": 0.06, "grand_agora": 0.06, "boulevard": 0.25, "avenue": 0.25, "ruins": 0.2,
	"carrot_farm": 0.15, "onion_farm": 0.15, "wheat_farm": 0.15, "sheep": 0.3, "goat": 0.3, "cattle": 0.4, "olive_tree": 0.8,
	"grapevine": 0.5, "flower_garden": 0.2, "hippodrome": 0.12}
const WALKER_COLORS := {
	"deliveryman": Color(0.55, 0.35, 0.15), "food_vendor": Color(0.95, 0.80, 0.30), "fleece_vendor": Color(0.9, 0.9, 0.9),
	"shepherd": Color(0.3, 0.7, 0.3), "trade_caravan": Color(0.6, 0.3, 0.6),
	"water_bearer": Color(0.25, 0.55, 1.0), "superintendent": Color(1.0, 0.75, 0.2),
	"watchman": Color(0.9, 0.2, 0.2), "athlete": Color(1.0, 1.0, 1.0), "peddler": Color(0.95, 0.6, 0.1),
	"wolf": Color(0.35, 0.35, 0.38), "artisan": Color(0.85, 0.5, 0.2), "ox_cart": Color(0.5, 0.4, 0.3),
	"priest": Color(0.95, 0.95, 0.6), "hoplite": Color(0.6, 0.1, 0.1), "rabble": Color(0.7, 0.3, 0.2),
	"horseman": Color(0.4, 0.05, 0.05), "immigrant": Color(0.8, 0.8, 0.6),
	"calydonian_boar": Color(0.25, 0.15, 0.1), "ares_warriors": Color(0.5, 0.0, 0.0),
	"trireme": Color(0.85, 0.9, 1.0), "transport": Color(0.45, 0.3, 0.15), "warship": Color(0.15, 0.15, 0.2),
}

var sim := BoSimulation.new()
var label := Label.new()  # developer overlay (hash, demo script); player texts are in build_ui.gd
var ui: CanvasLayer
var ghost := Node3D.new()
var touches := {}  # finger index -> position, for the pinch zoom
var tick_accumulator := 0.0
var tiles := MultiMeshInstance3D.new()
var building_nodes := {}  # id -> Node3D
var fort_tiles := {}  # Vector2i -> the id of the wall, tower or gatehouse on that tile (wall_pick)
var atlantean_city := false  # the city's culture (gdext get_scenario `atlantean`, P:16-17): its towers' model
var crossing_tiles := {}  # Vector2i -> the crossing (or bridge) with a model over it: [id, its first tile, its length, along x, bridge]
var sheep_models := {}  # a sheep's id -> its model (MeshInstance3D): it strolls and grazes about its tile (sheep_pose)
var stroll_time := 0.0  # seconds of the sheep's strolling (presentation only, not the simulation's time)
# Building models (docs/ASSETY.md, tools/blender/models.py): one mesh per model, one shared material; a building
# without a model keeps its box. Houses have a model per level: common_housing_<level>.
var models_dir := "res://models/"  # a comparison (screenshot.gd models=) may point elsewhere
const BUILD_VISUAL_DAYS := 4.0  # the visual building phase (O-005); the building works from the first tick
const AGE_FULL_DAYS := 1920.0   # ten years of weathering [ZAŁOŻENIE]
var model_meshes := {}  # model name -> Mesh, or null when there is none
var building_material: ShaderMaterial
var ruin_materials := {}  # ruin model name -> ShaderMaterial carrying its fall (bo_collapse.py), or null
var falling := {}  # ruin's building id -> seconds since the house fell; the fall plays out (RUIN_FALL s)
const RUIN_FALL := 3.0
# Two views of a house (tools/blender/models.py): brick by brick close up, simple shapes from afar (<name>_lod1).
const LOD_CLOSE_SIZE := 26.0  # the camera's size in tiles under which the close view shows
var lod_close := false
var young := {}  # building id -> placing day: going up, its building phase follows every frame
var walker_nodes := {}  # id -> MeshInstance3D
var cam := Camera3D.new()
var cam_target := Vector3(30, 0, 24)

# The demo (scenarios/demo.json and demo_build.json, generated by tools/make_demo.py): a 120x100 map (the city in
# rows 0-59, an empty shore for the models' showcases across the strait) with every
# terrain and spawn point; the autopilot builds the city in stages, day by day, like the player (the owner's
# rule: the demo can be won and shows every mechanic; the core gate test core/tests/test_demo.cpp wins it).
var save_path := "user://autosave.bo"  # tests use their own file
var use_save := true  # tests and the screenshot harness switch it off
# Which demo (docs/DECYZJE.md 2026-11-27): "greek" (tools/make_demo.py) or "atlantis" (tools/make_demo_atlantis.py,
# Atlantean buildings only there, P:16-17); kept in user://demo.cfg, each with its own autosave.
const DEMO_CFG := "user://demo.cfg"
const DEMOS := {"greek": ["res://scenarios/demo.json", "res://scenarios/demo_build.json", "user://autosave.bo"],
	"atlantis": ["res://scenarios/demo_atlantis.json", "res://scenarios/demo_atlantis_build.json",
		"user://autosave_atlantis.bo"],
	# The gods' adventure (doc 23): the parent city, then its colony, each with its own autopilot.
	"gods": ["res://scenarios/demo_gods.json", "res://scenarios/demo_gods_build.json", "user://autosave_gods.bo",
		"res://scenarios/demo_gods_colony_build.json"],
	# The expansion's army (tools/make_demo_atlantis_army.py, P:15-19): its own city by the sea.
	"atlantis_army": ["res://scenarios/demo_atlantis_army.json", "res://scenarios/demo_atlantis_army_build.json",
		"user://autosave_atlantis_army.bo"],
	# The expansion's gods (tools/make_demo_atlantis_gods.py, P:20-26): Hera, Atlas, the Citadel of Poseidon.
	"atlantis_gods": ["res://scenarios/demo_atlantis_gods.json", "res://scenarios/demo_atlantis_gods_build.json",
		"user://autosave_atlantis_gods.bo"],
	# The Atlantean elite (tools/make_demo_atlantis_elite.py, P:15, P:18-19): spearmen, charioteers, chariots.
	"atlantis_elite": ["res://scenarios/demo_atlantis_elite.json", "res://scenarios/demo_atlantis_elite_build.json",
		"user://autosave_atlantis_elite.bo"],
	# The expansion's heroes (tools/make_demo_heroes.py, P:23-24): Atalanta and Bellerophon at work.
	"heroes": ["res://scenarios/demo_heroes.json", "res://scenarios/demo_heroes_build.json", "user://autosave_heroes.bo"],
	# The expansion's wonders (tools/make_demo_atlantis_wonders.py, P:26-28): every monument, so every model stands.
	"atlantis_wonders": ["res://scenarios/demo_atlantis_wonders.json",
		"res://scenarios/demo_atlantis_wonders_build.json", "user://autosave_atlantis_wonders.bo"]}
const DEMO_ORDER := ["greek", "atlantis", "gods", "atlantis_army", "atlantis_gods", "atlantis_elite", "heroes",
	"atlantis_wonders"]
var demo := "greek"

static func chosen_demo() -> String:
	var cfg := ConfigFile.new()
	return cfg.get_value("demo", "id", "greek") if cfg.load(DEMO_CFG) == OK else "greek"

# A new game in the other demo: the choice is kept, the scene starts again.
func switch_demo(id: String) -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("demo", "id", id)
	cfg.save(DEMO_CFG)
	get_tree().reload_current_scene()
const MAX_FPS := 60
var demo_status := ""
var demo_note := ""

func _ready() -> void:
	Engine.max_fps = MAX_FPS  # docs/07-TECHNOLOGIA.md: 60 steady, the 120 Hz screen not used in full (heat)
	demo = chosen_demo() if use_save else demo
	if save_path == "user://autosave.bo":  # tests set their own
		save_path = DEMOS[demo][2]
	var err: String = _start_demo()
	if err != "":
		push_error(err)
	var restored := use_save and _load_game()
	var order_err: String = sim.load_build_order(_build_order())  # after a load: days to come
	if order_err != "":
		push_error(order_err)
	if not restored:
		sim.apply_build_order()  # day 0 of the build order
	_build_environment()
	atlantean_city = bool(sim.get_scenario().get("atlantean", false))
	add_child(tiles)
	label.add_theme_font_size_override("font_size", 13)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ui = preload("res://scenes/ui/build_ui.gd").new()
	add_child(ui)
	ui.setup(self)
	ui.dev_slot.add_child(label)  # the developer line in the left column, under the status
	apply_ui_scale()
	if not get_window().size_changed.is_connected(apply_ui_scale):
		get_window().size_changed.connect(apply_ui_scale)
	ghost.name = "Ghost"
	add_child(ghost)
	if restored:
		_restore_buildings()
		_redraw_walls(fort_tiles.duplicate())  # each wall once all its neighbours are back
	sim.step(1)
	_handle_events(sim.drain_events())
	_rebuild_tiles()
	_update_label()

# The interface in dp (ui_scale.gd): from the screen's density or the system scale and the player's slider.
# A headless run (tests) keeps the canvas the test sets.
func apply_ui_scale() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var f := UiScale.device_factor(UiScale.saved_percent())
	UiScale.apply(get_window(), f)
	if ui != null:
		ui.set_safe_insets(UiScale.safe_insets(get_window(), f))

func _adventure() -> bool:
	return DEMOS[demo].size() > 3

func _start_demo() -> String:
	return sim.start_adventure("res://data", DEMOS[demo][0]) if _adventure() else \
		sim.start_scenario("res://data", DEMOS[demo][0])

# The autopilot of the episode being played: the colony has its own (scenarios/README.md).
func _build_order() -> String:
	return DEMOS[demo][3] if _adventure() and sim.get_adventure().get("in_colony", false) else DEMOS[demo][1]

# A won episode of the adventure: on to the next (the demo founds the first colony offered); the new map comes
# with a fresh scene from the save.
func _next_episode() -> void:
	var next: String = sim.continue_adventure()
	if next == "choose_colony":
		var choices: PackedStringArray = sim.get_adventure()["colony_choices"]
		if choices.is_empty() or sim.found_colony(choices[0]) != "":
			return
	if next == "victory":
		demo_note = tr("msg.adventure_won")
		return
	save_game()
	get_tree().reload_current_scene()

# Save and autosave (06-MOBILE-UX: pause and autosave when leaving the app): the whole state in one file.
func save_game() -> void:
	if not use_save:
		return
	var f := FileAccess.open(save_path, FileAccess.WRITE)
	if f != null:
		f.store_buffer(sim.save())

func _load_game() -> bool:
	if not FileAccess.file_exists(save_path):
		return false
	var demo_size := Vector2i(sim.get_map_width(), sim.get_map_height())
	var err: String = sim.load(FileAccess.get_file_as_bytes(save_path))
	if err == "" and not _adventure() and Vector2i(sim.get_map_width(), sim.get_map_height()) != demo_size:
		err = "a save of an older demo map"  # the autopilot builds on the current map only
	if err != "" and err != "save.data_version_mismatch":
		push_warning("save not loaded: " + err)
		_start_demo()
		return false
	return true

# A new game: the save goes, the scene starts again.
func new_game() -> void:
	if FileAccess.file_exists(save_path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(save_path))
	get_tree().reload_current_scene()

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_APPLICATION_PAUSED or \
			what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		save_game()

# Buildings of a loaded state (no placement events come for them).
func _restore_buildings() -> void:
	for b in sim.get_buildings():
		_add_building({"id": b["id"], "building_type": b["type"], "x": b["x"], "y": b["y"], "width": b["width"],
			"height": b["height"], "parent": b["parent"], "age_days": b.get("age_days", 0),
			"placed_day": float(b.get("placed_day", 0)), "rotation": b.get("rotation", 0),
			"house_level": b.get("house_level", 0), "population": b.get("population", 0),
			"abandoned": b.get("abandoned", false), "dedication": b.get("dedication", "")})

# Demo script: the autopilot's commands for the days that passed; a line of progress for the overlay.
func _demo_day() -> void:
	sim.apply_build_order()
	var scenario: Dictionary = sim.get_scenario()
	var met := 0
	for g in scenario["goals"]:
		met += 1 if g["met"] else 0
	demo_status = "cele %d/%d   prośby %d   kompanie %d" % [met, scenario["goals"].size(),
		scenario["requests"].size(), sim.get_companies().size()]
	for b in sim.get_buildings():
		if b.has("sanctuary_complete"):
			demo_status += "   %s: %s" % [b["type"], "gotowe" if b["sanctuary_complete"] else "budowa"]
	if demo_note != "":
		demo_status += "\n" + demo_note
	var cities: Array = sim.get_cities()
	if cities.size() > 1 and cities[1]["tribute_demand"] > 0:
		demo_status += "   trybut dla Sparty %d dr/rok" % cities[1]["tribute_demand"]

func _process(delta: float) -> void:
	stroll_time += delta
	for id in sheep_models.keys():
		var sm: MeshInstance3D = sheep_models[id]
		if not is_instance_valid(sm):
			sheep_models.erase(id)
			continue
		var pose := sheep_pose(id, stroll_time)
		var basis := Basis(Vector3.UP, pose.z)
		sm.transform = Transform3D(basis, sm.get_meta("centre") + Vector3(pose.x, 0, pose.y) - basis * Vector3(0.5, 0, 0.5))
	tick_accumulator += delta * ticks_per_second
	var ticks := int(tick_accumulator)
	if ticks > 0:
		tick_accumulator -= ticks
		# Day by day: the autopilot issues its commands at each day start, as in the core gate test, however
		# many days one frame covers at high speed.
		while ticks > 0:
			var n: int = mini(ticks, TICKS_PER_DAY - sim.get_tick() % TICKS_PER_DAY)
			sim.step(n)
			ticks -= n
			_handle_events(sim.drain_events())
			if sim.get_tick() % TICKS_PER_DAY == 0:
				_demo_day()
				_update_monuments()
				_update_looks()
				if overlay != "appeal":  # the appeal view tints the tiles instead
					_update_roads()
				if overlay != "":
					set_overlay(overlay)  # the columns follow the day
				if sim.get_day_in_month() == 0:
					save_game()  # once a month of game time
		_update_label()
		ui.update_status()
		_update_race()
	_sync_walkers()
	_run_race(delta)
	_grow_young()
	_run_falls(delta)

func _unhandled_input(event: InputEvent) -> void:
	# Two fingers: pinch zoom (06-MOBILE-UX). The mouse wheel zooms on PC.
	if event is InputEventScreenTouch:
		if event.pressed:
			touches[event.index] = event.position
		else:
			touches.erase(event.index)
		return
	if event is InputEventScreenDrag:
		if touches.size() >= 2 and touches.has(event.index):
			# Two fingers: the gap zooms, the move pans (one finger draws in the drag-building modes).
			var other: Vector2 = touches[touches.keys()[0] if touches.keys()[0] != event.index else touches.keys()[1]]
			var before: float = (touches[event.index] as Vector2).distance_to(other)
			touches[event.index] = event.position
			var after: float = event.position.distance_to(other)
			if before > 1.0 and after > 1.0:
				_zoom(before / after)
			_pan(event.relative * 0.5)
		return
	if event is InputEventMouseButton and event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		_zoom(0.9 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.1)
		return
	if touches.size() >= 2:
		return  # the second finger zooms; the mouse events emulated from the first do not pan meanwhile
	if ui != null and not (event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_RIGHT) and ui.map_input(event):
		return
	# One finger (mouse events emulated from touch) pans the camera; the right mouse button too on PC.
	if event is InputEventMouseMotion and event.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT):
		_pan(event.relative)

func _pan(rel: Vector2) -> void:
	var k := cam.size / float(get_viewport().get_visible_rect().size.y)
	var right := cam.global_transform.basis.x
	var fwd := Vector3(cam.global_transform.basis.z.x, 0, cam.global_transform.basis.z.z).normalized()
	cam_target -= (right * rel.x + fwd * rel.y * 1.4) * k
	_place_camera()

func _zoom(factor: float) -> void:
	cam.size = clampf(cam.size * factor, 12.0, 80.0)
	cam.far = 36.0 + 2.0 * cam.size + 20.0  # the depth range of _place_camera
	_apply_lod()

# The tile under a screen point: the camera ray meets the ground plane (y = 0).
func screen_to_tile(pos: Vector2) -> Vector2i:
	var origin := cam.project_ray_origin(pos)
	var dir := cam.project_ray_normal(pos)
	if absf(dir.y) < 0.0001:
		return Vector2i(-1, -1)
	var p := origin + dir * (-origin.y / dir.y)
	var t := Vector2i(int(floor(p.x)), int(floor(p.z)))
	if t.x < 0 or t.y < 0 or t.x >= sim.get_map_width() or t.y >= sim.get_map_height():
		return Vector2i(-1, -1)
	return t

# The placement ghost (E7): one translucent box a tile, green where it may stand, red where not (or what
# will be demolished).
func show_ghost(good: PackedVector2Array, bad: PackedVector2Array) -> void:
	clear_ghost()
	for pair in [[good, Color(0.2, 0.9, 0.3, 0.55)], [bad, Color(0.95, 0.2, 0.2, 0.55)]]:
		var mat := StandardMaterial3D.new()
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.albedo_color = pair[1]
		var box := BoxMesh.new()
		box.size = Vector3(0.95, 0.4, 0.95)
		box.material = mat
		for t in pair[0]:
			var m := MeshInstance3D.new()
			m.mesh = box
			m.position = Vector3(t.x + 0.5, 0.2, t.y + 0.5)
			ghost.add_child(m)

func clear_ghost() -> void:
	for c in ghost.get_children():
		c.queue_free()

func _update_label() -> void:
	# Player-facing text will come from translation catalogs (docs/PRAKTYKI.md ch. 12); this is a debug overlay.
	label.text = "walkers %d   hash %s\n%s" % [walker_nodes.size(), sim.get_state_hash(), demo_status]

func _handle_events(events: Array) -> void:
	var tiles_dirty := false
	var track_dirty := false  # a stade came, went or got a crosswalk: every stade's piece is picked again
	var fort_dirty := {}  # tiles beside a wall, tower or gate that came or went: their walls' pieces are picked again
	var arches_dirty := false  # a column came or went: the arches between neighbouring columns are set again
	for e in events:
		match e["type"]:
			"building_placed":
				_add_building(e)
				track_dirty = track_dirty or e["building_type"] == "hippodrome"
				arches_dirty = arches_dirty or e["building_type"] == "column"
				if e["building_type"] in FORTS:
					_fort_changed(e, fort_dirty)
			"building_removed":
				if building_nodes.has(e["id"]):
					track_dirty = track_dirty or building_nodes[e["id"]].get_meta("placed", {}).get("building_type", "") == "hippodrome"
					arches_dirty = arches_dirty or building_nodes[e["id"]].get_meta("placed", {}).get("building_type", "") == "column"
					if building_nodes[e["id"]].get_meta("placed", {}).get("building_type", "") in FORTS:
						_fort_changed(building_nodes[e["id"]].get_meta("placed", {}), fort_dirty, true)
				for at in crossing_tiles.keys():
					if crossing_tiles[at][0] == int(e["id"]):
						crossing_tiles.erase(at)
				if building_nodes.has(e["id"]):
					building_nodes[e["id"]].queue_free()
					building_nodes.erase(e["id"])
				tiles_dirty = true
			"tile_changed":
				tiles_dirty = true
				track_dirty = track_dirty or _redraw_track_at(e["x"], e["y"])
			"walker_spawned":
				_add_walker(e["id"], e["walker_type"])
			"walker_removed":
				if walker_nodes.has(e["id"]):
					walker_nodes[e["id"]].queue_free()
					walker_nodes.erase(e["id"])
			"monster_appeared":
				demo_note = "potwór: %s" % e["monster"]
			"monster_slain":
				demo_note = "potwór pokonany: %s" % e["monster"]
			"request_closed", "city_request", "episode_won", "episode_lost", "debt_notice":
				if ui != null and ui.report.visible:
					ui.refresh_report()
				if e["type"] == "episode_won" and _adventure():
					_next_episode.call_deferred()
			"games_held":
				demo_note = "igrzyska %s: %s%s" % [e["game"], "wygrane" if e["won"] else ("przegrane" if e["invited"] else "bez zaproszenia"),
					", miasto gospodarzem" if e["hosted"] else (", prawo do organizacji przepadło" if e["right_lost"] else "")]
			"oracle_spoke":
				if ui != null:
					ui.show_prophecy(e)
			"city_rebelled":
				demo_note = "bunt: %s" % sim.get_cities()[e["city"]]["id"]
			"city_gift":
				demo_note = "dar od %s: %d dr" % [sim.get_cities()[e["city"]]["id"], e["amount"]]
			"walker_petrified":  # Z:128: Medusa's gaze
				demo_note = tr("msg.walker_petrified")
			"god_helped":  # Z:119-122: a blessing without a prayer
				demo_note = tr("msg.god_helped") % tr("god.%s" % e["god"])
			"god_attacked":
				demo_note = "gniew boga: %s%s" % [e["god"], " (odparty)" if e["repelled"] else ""]
			"disaster":
				if e["kind"] == "fire_started" and building_nodes.has(e["building"]):
					_tint(building_nodes[e["building"]], Color(0.9, 0.25, 0.1))  # placeholder for fire effects (E)
	if arches_dirty:
		_redraw_arches()
	if track_dirty:
		_redraw_hippodrome()
	if not fort_dirty.is_empty():
		_redraw_walls(fort_dirty)
	if tiles_dirty:
		_rebuild_tiles()

func _tint(node: Node3D, color: Color) -> void:
	for child in node.get_children():
		if child is MeshInstance3D and child.name != "Model":  # a model shows the fire through its shader
			var mat := StandardMaterial3D.new()
			mat.albedo_color = color
			child.material_override = mat

# Special views (See ..., docs/gameplay/16-interfejs-referencyjny.md; docs/06-MOBILE-UX.md): the buildings
# the view is not about lie flat, those it is about carry a column of their value; "appeal" tints the tiles.
# Presentation only: the values come from the core (BoSimulation.get_overlay).
const OVERLAY_VIEWS := ["water", "hygiene", "fire", "collapse", "unrest", "taxes", "culture", "supplies",
	"employment", "security", "appeal"]
const RISK_VIEWS := ["fire", "collapse", "unrest"]  # high is bad
var overlay := ""
var overlay_nodes: Array = []

func set_overlay(view: String) -> void:
	var was_appeal := overlay == "appeal"
	if ui != null and view != overlay:
		ui.update_legend(view)
	overlay = view
	if outline != null:  # the special views draw flat columns and tiles: no ink on them
		outline.visible = outline_level > 0 and view == ""
	for n in overlay_nodes:
		n.queue_free()
	overlay_nodes.clear()
	for id in building_nodes:
		building_nodes[id].scale = Vector3.ONE
	if view == "appeal":
		_tint_appeal(true)
	elif was_appeal:
		_rebuild_tiles()
	if view == "" or view == "appeal":
		return
	var values := {}
	for e in sim.get_overlay(view):
		values[e["id"]] = e["value"]
	for id in building_nodes:
		if not values.has(id):
			building_nodes[id].scale = Vector3(1, 0.12, 1)  # not this view's: flat
	for b in sim.get_buildings():
		if not values.has(b["id"]):
			continue
		var v: float = values[b["id"]] / 100.0
		var good := 1.0 - v if view in RISK_VIEWS else v
		var column := MeshInstance3D.new()
		var box := BoxMesh.new()
		var h := 0.15 + 2.5 * v
		box.size = Vector3(0.45, h, 0.45)
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.85, 0.2, 0.15).lerp(Color(0.2, 0.75, 0.3), good)
		box.material = mat
		column.mesh = box
		column.position = Vector3(b["x"] + b["width"] / 2.0, 1.0 + h / 2.0, b["y"] + b["height"] / 2.0)
		add_child(column)
		overlay_nodes.append(column)

# See Appeal (Z:47): the tiles from dark (repelling) to bright (attractive).
func _tint_appeal(_on: bool) -> void:
	var w: int = sim.get_map_width()
	for i in tiles.multimesh.instance_count:
		var a: float = clampf((sim.get_appeal(i % w, i / w) + 30) / 80.0, 0.0, 1.0)
		tiles.multimesh.set_instance_color(i, Color(0.15, 0.12, 0.25).lerp(Color(1.0, 0.95, 0.6), a))
		tiles.multimesh.set_instance_custom_data(i, Color(0, 0, 0, 0))  # the tint shows, not the paving
		road_shown.erase(i)

# The road's look follows its area's appeal (Z:156, docs/gameplay/20-atrakcyjnosc-i-budynki.md): a road on a
# tile whose appeal is above ROAD_PAVED_APPEAL is paved in fine irregular stones (ground.gdshader), the same as
# the fountain's floor; else the plain road. As in the reference (S-008, eZeus eRoad::getTexture: the pretty
# road where appeal > 3). Presentation only: the core's roads are the same either way. Kept daily.
const ROAD_PAVED_APPEAL := 3
var road_tiles: Array[int] = []  # the indices of the tiles with a road, for the daily look
var road_shown := {}  # tile index -> the look it shows (the multimesh's custom data, kept here to read back)

static func road_look(road: bool, roadblock: bool, appeal: int) -> float:
	if not road or roadblock:
		return 0.0
	return 2.0 if appeal > ROAD_PAVED_APPEAL else 1.0

# A slope's tile (L-099, S-009; the core's Tile.ramp): a ramp rises one level (0.5) over its tile, a half slope's
# two tiles half a level each (the lower from its level, the upper from half way up). Returns the tile's middle
# above its level and its tilt (the direction it rises, x and z, times the rise per tile); none for flat land.
static func tile_slope(ramp: int) -> Dictionary:
	if ramp <= 0:
		return {"lift": 0.0, "rise": Vector2.ZERO}
	var dir := (ramp - 1) % 4 if ramp <= 4 else ((ramp - 5) % 4 if ramp <= 8 else (ramp - 9) % 4)
	var v: Vector2 = [Vector2(0, -1), Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)][dir]
	if ramp <= 4:
		return {"lift": 0.25, "rise": v * 0.5}
	return {"lift": 0.125 if ramp <= 8 else 0.375, "rise": v * 0.25}

func _update_roads() -> void:
	var w: int = sim.get_map_width()
	for i in road_tiles:
		var t: Dictionary = sim.get_tile(i % w, i / w)
		var look := road_look(t["road"], t["roadblock"], sim.get_appeal(i % w, i / w))
		if road_shown.get(i, -1.0) != look:
			tiles.multimesh.set_instance_custom_data(i, Color(look, 0, 0, 0))
			road_shown[i] = look

func _rebuild_tiles() -> void:
	var w: int = sim.get_map_width()
	var h: int = sim.get_map_height()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	var quad := BoxMesh.new()
	quad.size = Vector3(0.98, 0.1, 0.98)
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/ground.gdshader")
	quad.material = mat
	mm.mesh = quad
	mm.instance_count = w * h
	road_tiles.clear()
	road_shown.clear()
	for y in h:
		for x in w:
			var t: Dictionary = sim.get_tile(x, y)
			var color: Color = TERRAIN_COLORS.get(t["terrain"], Color(0.6, 0.6, 0.6))
			var height: float = -0.05 + 0.5 * float(t["elevation"])
			if t["terrain"] == "water":
				height = -0.2
			if t["road"] and not (t["terrain"] == "water" and crossing_tiles.has(Vector2i(x, y))):
				# The water under a crossing's model stays water. A roadblock is a model on the road
				# (_update_roadblocks); the flat colour only where it has none.
				color = ROADBLOCK_COLOR if t["roadblock"] and _model("roadblock") == null else ROAD_COLOR
			var i := y * w + x
			var slope := tile_slope(int(t.get("ramp", 0)))
			var basis := Basis()
			var rise: Vector2 = slope["rise"]
			var sink := 0.0
			if rise != Vector2.ZERO:  # tilted to rise toward its direction, as long as the slope it covers, and deep
				# enough that its raised end still reaches the ground (no gap under it)
				var along := Vector3(rise.x, 0, rise.y).normalized()
				var angle := atan(rise.length())
				var deep := (0.1 + 2.0 * (float(slope["lift"]) + rise.length())) / 0.1
				var tilt := Basis(along.cross(Vector3.UP).normalized(), angle)
				basis = tilt * Basis.from_scale(Vector3(1.0 / cos(angle) if along.x != 0 else 1.0, deep, 1.0 / cos(angle) if along.z != 0 else 1.0))
				sink = (deep - 1.0) * 0.05
			var centre := height + float(slope["lift"]) - sink
			if rise == Vector2.ZERO and t["elevation"] > 0 and t["terrain"] != "water":
				# A raised tile reaches down to the ground: its sides are the cliff's face, no gap shows under it.
				var top := height + 0.05
				var depth := top + 0.1
				basis = Basis().scaled(Vector3(1, depth / 0.1, 1))
				centre = top - depth / 2.0
			mm.set_instance_transform(i, Transform3D(basis, Vector3(x + 0.5, centre, y + 0.5)))
			mm.set_instance_color(i, color)
			var look := road_look(t["road"], t["roadblock"], sim.get_appeal(x, y))
			mm.set_instance_custom_data(i, Color(look, 0, 0, 0))
			if t["road"]:
				road_tiles.append(i)
				road_shown[i] = look
	tiles.multimesh = mm
	_update_roadblocks()

# The roadblocks (Z:19-20; docs/STYL-BUDOWLI.md ch. 17): a flag of a road tile in the core, a model on that road
# here, laid across it; its story from the tile, kept for good. Presentation only.
const ROADBLOCK_STORIES := ["beam", "trestle"]
var roadblock_nodes := {}  # tile index -> MeshInstance3D
var roadblock_ruins := {}  # tile index -> MeshInstance3D: a roadblock fallen in an earthquake or lava, on its rock

static func roadblock_story(i: int) -> String:
	return ROADBLOCK_STORIES[(_house_bits(i) >> 5) % ROADBLOCK_STORIES.size()]

func _road_at(x: int, y: int) -> bool:
	return x >= 0 and y >= 0 and x < sim.get_map_width() and y < sim.get_map_height() and sim.get_tile(x, y)["road"]

# The model's road runs west-east, its barrier across it (north-south). A road that runs north-south (more road
# north and south of the tile than east and west) turns it a quarter, counter-clockwise from above.
func roadblock_turn(x: int, y: int) -> int:
	var ns := int(_road_at(x, y - 1)) + int(_road_at(x, y + 1))
	var ew := int(_road_at(x - 1, y)) + int(_road_at(x + 1, y))
	return 1 if ns > ew else 0

func _update_roadblocks() -> void:
	var w: int = sim.get_map_width()
	var keep := {}
	if _model("roadblock") != null:
		for i in road_tiles:
			var t: Dictionary = sim.get_tile(i % w, i / w)
			if t["roadblock"]:
				keep[i] = true
	for i in roadblock_nodes.keys():
		if not keep.has(i):
			var gone: MeshInstance3D = roadblock_nodes[i]
			var at: Dictionary = sim.get_tile(i % w, i / w)
			if not at["road"] and at["terrain"] == "rock":  # wrath.cpp: the quake's cracks took the road; it falls there
				_fall_roadblock(i, gone)
			gone.queue_free()
			roadblock_nodes.erase(i)
	for i in roadblock_ruins.keys():  # the rubble stays on its rock until a road is laid there again
		if sim.get_tile(i % w, i / w)["road"]:
			roadblock_ruins[i].queue_free()
			roadblock_ruins.erase(i)
	for i in keep:
		var x: int = i % w
		var y: int = i / w
		var t: Dictionary = sim.get_tile(x, y)
		var name := "roadblock_" + roadblock_story(i)
		if _model(name) == null:
			name = "roadblock"
		var mi: MeshInstance3D = roadblock_nodes.get(i)
		if mi == null:
			mi = MeshInstance3D.new()
			mi.name = "Roadblock"
			mi.material_override = _model_material(name)
			add_child(mi)
			roadblock_nodes[i] = mi
		mi.mesh = _view_mesh(name)
		mi.set_meta("model", name)
		var turn := roadblock_turn(x, y)
		mi.set_meta("turn", turn)
		var slope := tile_slope(int(t.get("ramp", 0)))
		var ground := 0.5 * float(t["elevation"]) + float(slope["lift"])
		var basis := Basis(Vector3.UP, turn * PI / 2.0)
		var centre := Vector3(x + 0.5, ground, y + 0.5)
		mi.transform = Transform3D(basis, centre - basis * Vector3(0.5, 0, 0.5))

# A roadblock that falls (docs/STYL-BUDOWLI.md ch. 17, ch. 13): it is no building of the core, only a road tile's
# flag (Z:19-20, no risks), so only the gods' earthquake or lava takes it, with its road (wrath.cpp); its ruin
# falls in its place and turn, with dust.
func _fall_roadblock(i: int, gone: MeshInstance3D) -> void:
	var name := String(gone.get_meta("model", "roadblock")) + "_ruin"
	if _model(name) == null or _ruin_material(name) == null or roadblock_ruins.has(i):
		return
	var mi := MeshInstance3D.new()
	mi.name = "RoadblockRuin"
	mi.mesh = _model(name)
	mi.material_override = _ruin_material(name)
	mi.transform = gone.transform
	mi.set_meta("model", name)
	mi.set_instance_shader_parameter("collapse", 0.0)
	mi.set_instance_shader_parameter("damage", 2.0)
	add_child(mi)
	mi.add_child(make_dust(Vector3(0.5, 0, 0.5), Vector2(1, 1), false))
	roadblock_ruins[i] = mi
	roadblock_falls[i] = 0.0

var roadblock_falls := {}  # tile index -> seconds since its roadblock fell

func _add_building(e: Dictionary) -> void:
	# One box per building; boulevards and avenues get a box per ornament tile (the road between stays visible).
	var node := Node3D.new()
	if e["building_type"] in FORTS:
		for y in range(e["y"], e["y"] + e["height"]):
			for x in range(e["x"], e["x"] + e["width"]):
				fort_tiles[Vector2i(x, y)] = int(e["id"])
	if e["building_type"] in CROSSINGS and _model(e["building_type"] + "_1") != null:  # its model by its length
		var along_x: bool = int(e["width"]) > int(e["height"])
		var span: int = maxi(int(e["width"]), int(e["height"]))
		for i in span:
			var at := Vector2i(int(e["x"]) + (i if along_x else 0), int(e["y"]) + (0 if along_x else i))
			crossing_tiles[at] = [int(e["id"]), Vector2i(int(e["x"]), int(e["y"])), span, along_x, e["building_type"] == "bridge"]
	var bw: float = e["width"]
	var bh: float = e["height"]
	var height: float = FLAT_BUILDINGS.get(e["building_type"], 0.6 + 0.3 * bw)
	if e["parent"] != 0:
		height = 0.5  # stall on an agora
	var mat := StandardMaterial3D.new()
	mat.albedo_color = BUILDING_COLORS.get(e["building_type"], Color(0.8, 0.8, 0.8))
	var parts: Array = []
	var bridges: Array = []  # crosswalk tiles over a hippodrome stade (P:14)
	if e["building_type"] == "hippodrome" and _model("hippodrome_straight") == null:  # boxes without the models
		for y in range(e["y"], e["y"] + e["height"]):
			for x in range(e["x"], e["x"] + e["width"]):
				(bridges if sim.get_tile(x, y)["road"] else parts).append(Rect2(x, y, 1, 1))
	elif e["building_type"] in ["boulevard", "avenue"]:
		var road := Vector2i(-1, -1)  # the road tile under it: the one of its rectangle it does not own
		var own: Array = []
		for y in range(e["y"], e["y"] + e["height"]):
			for x in range(e["x"], e["x"] + e["width"]):
				if sim.get_tile(x, y)["building"] == e["id"]:
					own.append(Vector2i(x, y))
				else:
					road = Vector2i(x, y)
		for at in own:  # each ornament tile its piece, turned to the road (STYL-BUDOWLI ch. 71)
			var piece := ornament_piece(e["building_type"], at, road)
			if road.x < 0 or _model(piece[0]) == null:
				parts.append(Rect2(at.x, at.y, 1, 1))
				continue
			var pm := MeshInstance3D.new()
			pm.mesh = _view_mesh(piece[0])
			pm.material_override = _model_material(piece[0])
			var pb := Basis(Vector3.UP, int(piece[1]) * PI / 2.0)
			pm.transform = Transform3D(pb, Vector3(at.x + 0.5, 0, at.y + 0.5) - pb * Vector3(0.5, 0, 0.5))
			pm.set_meta("piece_model", piece[0])
			node.add_child(pm)
			_set_look(pm, {"age_days": e.get("age_days", 0)})
	elif e.has("levels") and _model(e["building_type"]) == null:  # a monument without its model: layer by layer (P:26-28, L-128)
		mat.albedo_color = BUILDING_COLORS.get(e["building_type"], Color(0.86, 0.82, 0.70))  # stone
		_add_layers(node, e, mat)
	elif e["building_type"] == "ruins" and _add_ruin(node, e):
		pass
	elif _model(_model_name(e["building_type"], e.get("house_level", 0), e["id"], e.get("bull", false), e)) != null:  # stalls too (their slot)
		var mi := MeshInstance3D.new()  # the building's model, its state set by _update_looks
		mi.name = "Model"
		mi.mesh = _view_mesh(_model_name(e["building_type"], e.get("house_level", 0), e["id"], e.get("bull", false), e))
		mi.material_override = _model_material(_model_name(e["building_type"], e.get("house_level", 0), e["id"], e.get("bull", false), e))
		_place_model(mi, e)
		node.add_child(mi)
		node.set_meta("model", _model_name(e["building_type"], e.get("house_level", 0), e["id"], e.get("bull", false), e))
		var placed: float = e.get("placed_day", sim.get_tick() / float(TICKS_PER_DAY))
		_set_look(mi, {"age_days": e.get("age_days", 0)})
		if e["building_type"] == "horse_ranch" and _model("horse_ranch_enclosure") != null:  # its own model beside it
			var enc := MeshInstance3D.new()
			enc.name = "Enclosure"
			enc.mesh = _view_mesh("horse_ranch_enclosure")
			enc.material_override = _model_material("horse_ranch_enclosure")
			var r := enclosure_rect(e["x"], e["y"], int(e.get("rotation", 0)))
			var basis := Basis(Vector3.UP, enclosure_turn(int(e.get("rotation", 0))) * PI / 2.0)
			var centre := Vector3(r.position.x + 1.5, 0, r.position.y + 1.5)
			enc.transform = Transform3D(basis, centre - basis * Vector3(1.5, 0, 1.5))
			node.add_child(enc)
			_set_look(enc, {"age_days": e.get("age_days", 0)})
		if e["building_type"] in SHRINES:  # the god on its pedestal, its own model (R-024)
			_put_statue(node, mi, e["building_type"], String(e.get("dedication", "")))
		if e["building_type"].begins_with("sanctuary_"):  # it goes up with its loads, not its age (sanctuary_build)
			mi.set_instance_shader_parameter("build", SANCTUARY_FOUNDATION)
		elif e.get("age_days", 0) < BUILD_VISUAL_DAYS:
			young[e["id"]] = placed
			_grow(mi, placed)
	else:
		parts.append(Rect2(e["x"], e["y"], bw, bh))
	for r in parts:
		var mesh := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(r.size.x - 0.15, height, r.size.y - 0.15)
		box.material = mat
		mesh.mesh = box
		mesh.position = Vector3(r.position.x + r.size.x / 2.0, height / 2.0, r.position.y + r.size.y / 2.0)
		node.add_child(mesh)
	var bridge_mat := StandardMaterial3D.new()
	bridge_mat.albedo_color = CROSSWALK_COLOR
	for r in bridges:  # a raised walkway above the track
		var mesh := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(0.9, 0.12, 0.9)
		box.material = bridge_mat
		mesh.mesh = box
		mesh.position = Vector3(r.position.x + 0.5, height + 0.25, r.position.y + 0.5)
		node.add_child(mesh)
	node.set_meta("placed", e)
	add_child(node)
	building_nodes[e["id"]] = node

# A fallen house (risks.cpp ruin_building: the core places the ruins on the same tiles in the tick the house
# collapsed or burned down, its building_placed before the house's building_removed): the ruin of that house's
# level in the house's place and turn, falling (the `collapse` seconds) and charred if it burned. Ruins with no
# house before them (a loaded save) lie at rest, of a level picked by their id. Others (not a house's plot) keep
# the plain box.
func _add_ruin(node: Node3D, e: Dictionary) -> bool:
	var house: MeshInstance3D = null
	var level := 2 + (_house_bits(e["id"]) >> 7) % 3
	var model := ""
	for id in building_nodes:
		var old: Node3D = building_nodes[id]
		var p: Dictionary = old.get_meta("placed", {})
		# A stall in an agora's first slot shares its corner: the agora (no parent) is what fell.
		if p.get("x", -1) == e["x"] and p.get("y", -1) == e["y"] and old.has_node("Model") and old.has_meta("model") \
				and int(p.get("parent", 0)) == 0:
			house = old.get_node("Model")  # the building that fell: a house, or any other with its own ruin
			model = String(old.get_meta("model"))
			if p.get("building_type", "") == "common_housing":
				level = int(model.split("_")[2])
			elif _model(model + "_ruin") == null and not model.ends_with("_ruin"):
				return false  # no ruin of its own yet: the plain box
	if house == null and (e["width"] != 2 or e["height"] != 2):
		return false
	var name := ""
	# The house's own ruin where its look has one (a shelter's tents differ), else its level's.
	var own := (model if model != "" else "common_housing_%d_%s" % [level, house_story(e["id"])]) + "_ruin"
	if model.ends_with("_ruin"):  # an abandoned elite house falls as the ruin it already is
		own = model
	if _model(own) != null and _ruin_material(own) != null:
		name = own
	for l in range(level, 0, -1):
		if name != "" or not model.begins_with("common_housing") and model != "":
			break
		if _model("common_housing_%d_ruin" % l) != null and _ruin_material("common_housing_%d_ruin" % l) != null:
			name = "common_housing_%d_ruin" % l
			break
	if name == "":
		return false
	var mi := MeshInstance3D.new()
	mi.name = "Ruin"
	mi.mesh = _model(name)
	mi.material_override = _ruin_material(name)
	if house != null:
		mi.transform = house.transform
		var fire = house.get_instance_shader_parameter("fire")  # null where never set
		var age = house.get_instance_shader_parameter("age")
		mi.set_instance_shader_parameter("fire", 3.0 if fire != null and fire > 0.0 else 0.0)
		mi.set_instance_shader_parameter("age", age if age != null else 0.0)
		mi.set_instance_shader_parameter("collapse", 0.0)
		falling[e["id"]] = 0.0
		node.add_child(make_dust(Vector3(e["x"] + e["width"] / 2.0, 0, e["y"] + e["height"] / 2.0),
			Vector2(e["width"], e["height"]), fire != null and fire > 0.0))
	else:
		var basis := Basis(Vector3.UP, house_turn(e["id"]) * PI / 2.0).scaled(Vector3.ONE * house_scale(e["id"]))
		mi.transform = Transform3D(basis, Vector3(e["x"] + 1.0, 0, e["y"] + 1.0) - basis * Vector3(1.0, 0, 1.0))
		mi.set_instance_shader_parameter("age", 0.5)
	mi.set_instance_shader_parameter("damage", 2.0)  # cracked, the plaster off; no lean, it lies where it fell
	node.add_child(mi)
	node.set_meta("ruin", name)
	if house != null and model in AGORAS:
		_add_stall_ruins(node, mi, e)
	return true

# An agora that burns takes its stalls with it (city.cpp remove_building: its slots go in the same tick, their
# removal after the ruin's placing): each stall's own ruin falls where the stall stood, in its turn, under the
# agora's ruin node (named Ruin..., played by _run_falls with it).
func _add_stall_ruins(node: Node3D, agora_ruin: MeshInstance3D, e: Dictionary) -> void:
	for id in building_nodes:
		var st: Node3D = building_nodes[id]
		var p: Dictionary = st.get_meta("placed", {})
		if not STALL_STORIES.has(p.get("building_type", "")) or not st.has_node("Model") or not st.has_meta("model"):
			continue
		if p["x"] < e["x"] or p["x"] >= e["x"] + e["width"] or p["y"] < e["y"] or p["y"] >= e["y"] + e["height"]:
			continue
		var name := String(st.get_meta("model")) + "_ruin"
		if _model(name) == null or _ruin_material(name) == null:
			continue
		var model: MeshInstance3D = st.get_node("Model")
		var mi := MeshInstance3D.new()
		mi.name = "RuinStall%d" % id
		mi.mesh = _model(name)
		mi.material_override = _ruin_material(name)
		mi.transform = node.transform.affine_inverse() * st.transform * model.transform
		for k in ["fire", "age", "collapse", "damage"]:
			mi.set_instance_shader_parameter(k, agora_ruin.get_instance_shader_parameter(k))
		node.add_child(mi)

# The dust of a fall (owner, 2026-11-28: "add the dust of the collapse"): a cloud that billows up from the foot
# of the house while the rubble comes down, rises, spreads a little past the plot and thins out. Sandy from
# brick, stone and plaster; grey ash after a fire. Presentation only; CPU particles (every renderer, a phone).
static func make_dust(centre: Vector3, size: Vector2, burned: bool) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.name = "Dust"
	p.position = centre
	p.one_shot = true
	p.amount = 200
	p.lifetime = 3.6
	p.explosiveness = 0.35  # most of it as the walls hit the ground, the rest as the roof comes down
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(size.x * 0.5, 0.35, size.y * 0.5)
	p.position.y = 0.35
	p.direction = Vector3(0, 1, 0)
	p.spread = 80.0
	p.initial_velocity_min = 0.3
	p.initial_velocity_max = 0.9
	p.gravity = Vector3(0, 0.08, 0)  # warm dust drifts up a little
	p.damping_min = 0.25
	p.damping_max = 0.5
	p.angle_min = 0.0
	p.angle_max = 360.0
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.0
	var grow := Curve.new()  # a puff swells as it thins
	grow.max_value = 3.0
	grow.add_point(Vector2(0.0, 0.35))
	grow.add_point(Vector2(0.4, 0.9))
	grow.add_point(Vector2(1.0, 2.4))
	p.scale_amount_curve = grow
	var tint := Color(0.36, 0.34, 0.33) if burned else Color(0.74, 0.64, 0.50)
	var ramp := Gradient.new()  # it comes up, holds, fades
	ramp.set_color(0, Color(tint, 0.0))
	ramp.set_color(1, Color(tint, 0.0))
	ramp.add_point(0.1, Color(tint, 0.75))
	ramp.add_point(0.55, Color(tint, 0.5))
	p.color_ramp = ramp
	var quad := QuadMesh.new()
	quad.size = Vector2(1.6, 1.6)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/dust.gdshader")
	quad.material = mat
	p.mesh = quad
	p.emitting = true
	p.finished.connect(p.queue_free)
	return p

# A ruin's fall from its .bin (tools/blender/bo_collapse.py: "BORU", frames, chunks, fps, then each frame's
# chunk transforms as 3 rows of 4 floats): a float texture, a chunk's row per texel, a frame per line.
func _ruin_material(name: String) -> ShaderMaterial:
	if not ruin_materials.has(name):
		ruin_materials[name] = _baked_material(models_dir + name + ".bin", "ruin")
	return ruin_materials[name]

# A building material with baked transforms (a ruin's fall, a work loop's frames) from a "BORU" file, or null.
func _baked_material(path: String, kind: String) -> ShaderMaterial:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null or f.get_buffer(4).get_string_from_ascii() != "BORU":
		return null
	var frames := f.get_32()
	var chunks := f.get_32()
	var fps := f.get_32()
	var data := f.get_buffer(frames * chunks * 48)
	if data.size() != frames * chunks * 48:
		return null
	var img := Image.create_from_data(chunks * 3, frames, false, Image.FORMAT_RGBAF, data)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/building.gdshader")
	mat.set_shader_parameter(kind + "_frames", ImageTexture.create_from_image(img))
	mat.set_shader_parameter(kind + "_len", frames)
	mat.set_shader_parameter(kind + "_fps", float(fps))
	return mat

# A building's material: its own where it has a work loop (R-020: <model>_loop.bin), else the shared one.
var loop_materials := {}

func _model_material(name: String) -> ShaderMaterial:
	if name.ends_with("_ruin"):  # an abandoned elite house: its ruin at rest (`collapse` -1: the last frame)
		return _ruin_material(name)
	if not loop_materials.has(name):
		loop_materials[name] = _baked_material(models_dir + name + "_loop.bin", "loop")
	return loop_materials[name] if loop_materials[name] != null else _building_material()

func _run_falls(delta: float) -> void:
	for id in falling.keys():
		var node: Node3D = building_nodes.get(id)
		if node == null or not node.has_node("Ruin"):
			falling.erase(id)
			continue
		falling[id] += delta
		var done: bool = falling[id] >= RUIN_FALL
		for c in node.get_children():  # the ruin and, under an agora, its stalls' ruins
			if c is MeshInstance3D and String(c.name).begins_with("Ruin"):
				(c as MeshInstance3D).set_instance_shader_parameter("collapse", -1.0 if done else falling[id])
		if done:
			falling.erase(id)
	for i in roadblock_falls.keys():
		var rb: MeshInstance3D = roadblock_ruins.get(i)
		if rb == null:
			roadblock_falls.erase(i)
			continue
		roadblock_falls[i] += delta
		var over: bool = roadblock_falls[i] >= RUIN_FALL
		rb.set_instance_shader_parameter("collapse", -1.0 if over else roadblock_falls[i])
		if over:
			roadblock_falls.erase(i)

# A house tells the story of its family (docs/ASSETY.md "Warianty i historie domów", R-018): picked from the
# building's id, so it stays through every level and every save; the core knows nothing of it.
const HOUSE_STORIES := ["shepherds", "potters", "gardeners"]

static func _house_bits(id: int) -> int:
	return (id * 2654435761 + 40503) & 0xffffffff  # Knuth's multiplicative hash: neighbours differ

static func house_story(id: int) -> String:
	return HOUSE_STORIES[(_house_bits(id) >> 5) % HOUSE_STORIES.size()]

# The elite house (docs/STYL-BUDOWLI.md ch. 67): the vacant plot until a family moves in (population 0), then its
# level (the core's 0-3: residence to estate) with the story its id picks; a house its family left (abandoned,
# Z:34) stands as the ruin of its level, at rest.
const ELITE_STORIES := ["athlete", "merchant", "priest"]

static func elite_story(id: int) -> String:
	return ELITE_STORIES[(_house_bits(id) >> 5) % ELITE_STORIES.size()]

static func elite_model(level: int, population: int, abandoned: bool, id: int) -> String:
	var name := "elite_housing_%d_%s" % [clampi(level + 1, 1, 4), elite_story(id)]
	if abandoned:
		return name + "_ruin"
	return name if population > 0 else "elite_housing_0"

# Turned a quarter at a time and a little smaller or not, house after house: the street gets its rhythm
# (R-018, point 8). Inside the footprint always: the turn is about its centre, the scale at most 1. The door
# (the model's south side) faces the nearest road: of the turns that do, the id picks one; with no road
# within ROAD_LOOK tiles, any turn. `turns` the allowed ones, by turn k the door looks S, E, N, W.
const ROAD_LOOK := 4

static func house_turn(id: int, turns: Array = [0, 1, 2, 3]) -> int:
	return turns[(_house_bits(id) >> 11) % turns.size()]

# The turns whose door looks at the nearest road from the footprint (x, y, w, h).
func door_turns(x: int, y: int, w: int, h: int) -> Array:
	var best := ROAD_LOOK + 1
	var turns: Array = []
	for k in 4:
		var d := ROAD_LOOK + 1
		for step in ROAD_LOOK:
			for i in (w if k % 2 == 0 else h):
				var t := Vector2i(x + i, y + h + step) if k == 0 else (Vector2i(x + w + step, y + i) if k == 1 \
					else (Vector2i(x + i, y - 1 - step) if k == 2 else Vector2i(x - 1 - step, y + i)))
				if t.x >= 0 and t.y >= 0 and t.x < sim.get_map_width() and t.y < sim.get_map_height() \
						and sim.get_tile(t.x, t.y)["road"]:
					d = step
					break
			if d <= ROAD_LOOK:
				break
		if d < best:
			best = d
			turns = [k]
		elif d == best and d <= ROAD_LOOK:
			turns.append(k)
	return turns if not turns.is_empty() else [0, 1, 2, 3]

static func house_scale(id: int) -> float:
	return 0.92 + 0.01 * float((_house_bits(id) >> 17) % 9)

func _place_model(mi: MeshInstance3D, e: Dictionary) -> void:
	var w: float = e.get("width", 1)
	var h: float = e.get("height", 1)
	var centre := Vector3(e["x"] + w / 2.0, 0, e["y"] + h / 2.0)
	var basis := Basis()
	var turn := 0
	if e["building_type"] == "common_housing":
		turn = house_turn(e["id"], door_turns(e["x"], e["y"], int(w), int(h)))
		basis = Basis(Vector3.UP, turn * PI / 2.0).scaled(Vector3.ONE * house_scale(e["id"]))
	elif e["building_type"] in AGORAS:
		turn = agora_turn(e["x"], e["y"], int(w), int(h))
		basis = Basis(Vector3.UP, turn * PI / 2.0)
	elif e["building_type"] in STALL_STORIES:
		turn = stall_turn(e["x"], e["y"], e.get("parent", 0))
		basis = Basis(Vector3.UP, turn * PI / 2.0)
	elif e["building_type"] in DOOR_TO_ROAD:
		turn = house_turn(e["id"], door_turns(e["x"], e["y"], int(w), int(h)))
		basis = Basis(Vector3.UP, turn * PI / 2.0)
	elif e["building_type"] in COAST_MODELS:
		turn = water_turn(int(e.get("rotation", 0)))
		basis = Basis(Vector3.UP, turn * PI / 2.0)
	elif e["building_type"] in ["palace", "stadium"] or e["building_type"].begins_with("sanctuary_"):  # the stadium
		# and the sanctuaries as the palace: the gate, the temple's front toward the camera
		turn = palace_turn(int(e.get("rotation", 0)))
		basis = Basis(Vector3.UP, turn * PI / 2.0)
	elif e["building_type"] in CROSSINGS:  # built north-south; a quarter turn when it runs east-west
		turn = 1 if w > h else 0
		basis = Basis(Vector3.UP, turn * PI / 2.0)
	elif e["building_type"] == "hippodrome":  # its piece's turn by its neighbours (hippodrome_pieces)
		turn = int(_hippodrome_pick(e["id"])[1])
		basis = Basis(Vector3.UP, turn * PI / 2.0)
	elif e["building_type"] == "wall":  # its piece's turn by its neighbours (wall_pick)
		turn = int(wall_pick(_wall_near(Vector2i(int(e["x"]), int(e["y"]))))[1])
		basis = Basis(Vector3.UP, turn * PI / 2.0)
	elif e["building_type"] == "gatehouse":  # built 5x3 with its road north-south; a quarter turn when 3x5
		turn = gate_turn(int(e.get("rotation", 0)))
		basis = Basis(Vector3.UP, turn * PI / 2.0)
	mi.set_meta("turn", turn)
	if e["building_type"] in ["sheep", "goat", "cattle"]:  # it strolls about its tile (_process, sheep_pose)
		mi.set_meta("centre", centre)
		sheep_models[e["id"]] = mi
	var mw := w if turn % 2 == 0 else h  # the model's own footprint: a quarter turn swaps it
	var mh := h if turn % 2 == 0 else w
	mi.transform = Transform3D(basis, centre - basis * Vector3(mw / 2.0, 0, mh / 2.0))

# The palace (tools/blender/bo_palace.py, docs/STYL-BUDOWLI.md ch. 49) is built with its front south on a 9x6 plot; the
# player may turn it (core city.cpp: an odd rotation swaps its footprint to 6x9). Two orientations, as the reference
# (docs/ASSETY.md): the front always toward the camera, south when it lies 9x6, east (a quarter turn) when 6x9.
# The stadium (tools/blender/bo_stadium.py, ch. 60) the same: built 10x5 with its gate south, 5x10 turned a quarter.
# A sanctuary's building phase (tools/blender/bo_sanctuary.py, docs/STYL-BUDOWLI.md ch. 78): the foundation, the
# paving and the temple's steps are laid at once (Z:116); the rest goes up with the share of the loads of marble,
# wood and sculptures built in (gdext `sanctuary_loads_total`, `sanctuary_loads_needed`); done when complete.
const SANCTUARY_FOUNDATION := 0.18  # every stage up to the krepis (its steps' stages 0.08-0.12)

static func sanctuary_build(b: Dictionary) -> float:
	if b.get("sanctuary_complete", false):
		return 1.0
	var total := maxi(int(b.get("sanctuary_loads_total", 0)), 1)
	var done := clampf(float(total - int(b.get("sanctuary_loads_needed", total))) / total, 0.0, 1.0)
	return minf(SANCTUARY_FOUNDATION + (1.0 - SANCTUARY_FOUNDATION) * done, 0.99)

static func palace_turn(rotation: int) -> int:
	return rotation % 2

# Coast buildings whose model has the water on its north (tools/blender/bo_fishery.py, docs/STYL-BUDOWLI.md ch. 25):
# the core keeps the water side as the building's rotation (placement.cpp place_on_coast: 0 N, 1 E, 2 S, 3 W);
# a turn by k quarters takes the model's north to north, west, south, east for k = 0..3.
const COAST_MODELS := ["fishery", "urchin_quay", "trireme_wharf", "frigate_wharf", "pier"]

# A boat's turn about +Y for its heading (the walker's dir 0 N, 1 E, 2 S, 3 W): the model's bow is its +x.
static func boat_heading(dir: int) -> float:
	return [PI / 2.0, 0.0, -PI / 2.0, PI][clampi(dir, 0, 3)]

# The heading (as boat_heading) towards a map offset: east 0, north PI/2 (the map's -y).
static func work_heading(to: Vector2) -> float:
	return atan2(-to.y, to.x) if to.length() > 0.0 else 0.0

# Her sail's build after she sets out: 0.9 furled, 1 set; its 5 strips (stages 0.91 ... 0.99) come one by one.
static func sail_build(seconds: float) -> float:
	return 0.9 + 0.1 * clampf(seconds / SAIL_UNFURL_S, 0.0, 1.0)

# The deck of a water crossing (tools/blender/bo_crossing.py deck_z, docs/STYL-BUDOWLI.md ch. 51): the small one
# (up to CROSSING_SMALL_MAX tiles) lies at the ground, the large rises in a hump over its middle, a sixth of its
# length and at most 1 tile (2 m); `s` tiles from its first end, the height in tiles. Walkers on it go up and down.
# The Atlantean bridge (P:19, ch. 52) rises at every length, ships always pass: 0.375 tiles over one tile to 1.1.
const CROSSINGS := ["water_crossing", "bridge"]
const CROSSING_SMALL_MAX := 3
const CROSSING_HUMP := 0.75

static func crossing_deck(span: int, s: float, bridge := false) -> float:
	if span <= CROSSING_SMALL_MAX and not bridge:
		return 0.0
	var top := minf(0.25 + 0.125 * span, 1.1) if bridge else minf(0.16 * span, 1.0)
	return top * pow(sin(PI * clampf(s / float(span), 0.0, 1.0)), CROSSING_HUMP)

# How high a walker at `p` (tiles) stands on a crossing's deck: 0 off every crossing.
func crossing_height(p: Vector2) -> float:
	var c: Array = crossing_tiles.get(Vector2i(floori(p.x), floori(p.y)), [])
	var hb: Array = hippodrome_bridges.get(Vector2i(floori(p.x), floori(p.y)), [])
	if not hb.is_empty():  # up the footbridge over the hippodrome
		return crosswalk_deck(hippodrome_local(p, hb[0], int(hb[1])).y)
	if c.is_empty():
		return 0.0
	var first: Vector2i = c[1]
	return crossing_deck(int(c[2]), (p.x - first.x) if c[3] else (p.y - first.y), c.size() > 4 and c[4])

static func water_turn(rotation: int) -> int:
	return (4 - rotation) % 4

# A fishery's states for its model (`store`, as a granary's slots): slot 0 its boat on the stocks in 4 stages
# (keel, ribs, bottom, sides) from how far it is built, slot 3 the timber for it in 4 layers, used up as it grows,
# slot 1 the boat moored by the jetty, slot 2 baskets of fish while a load waits; the boat out shows none of them.
static func fishery_slots(boat: int, loads: int, progress: float = 0.0) -> Vector4:
	var fish := (STORE_GOODS.find("fish") + 1) * 5
	var low := 0
	var high := fish + 1 if loads > 0 else 0
	if boat == 0:
		var stage := clampi(1 + int(floor(progress * 4.0)), 1, 4)
		low |= fish + stage
		high |= (fish + clampi(4 - int(floor(progress * 4.0)), 1, 4)) << 8
	elif boat == 1:
		low |= (fish + 1) << 8
	return Vector4(low, high, 0, 0)

# The urchin quay's baskets (docs/STYL-BUDOWLI.md ch. 26): one a load waiting, up to its 5 (data/production.json):
# slot 0 loads 1-4, slot 1 the fifth.
static func urchin_slots(loads: int) -> Vector4:
	var u := (STORE_GOODS.find("urchins") + 1) * 5
	var low := u + clampi(loads, 0, 4) if loads > 0 else 0
	var high := u + 1 if loads >= 5 else 0
	return Vector4(low | (high << 8), 0, 0, 0)

# The orange tenders' lodge's crates (docs/STYL-BUDOWLI.md ch. 28): one a load waiting, up to its 5
# (data/production.json): slot 0 loads 1-4, slot 1 the fifth, as the urchin quay's baskets.
static func crate_slots(good: String, loads: int) -> Vector4:
	var u := (STORE_GOODS.find(good) + 1) * 5
	var low := u + clampi(loads, 0, 4) if loads > 0 else 0
	var high := u + 1 if loads >= 5 else 0
	return Vector4(low | (high << 8), 0, 0, 0)

# The corral (docs/STYL-BUDOWLI.md ch. 34): the haunches of beef as crate_slots (slot 0 loads 1-4, slot 1 the
# fifth) and the cows held in the pen, 0-3, each with its hay (slot 2; gdext `penned`).
# The horse ranch (docs/STYL-BUDOWLI.md ch. 46): its wheat in sacks, a sack each 100 units (slot 0, 1-4; S-008 eZeus
# ehorseranch.cpp shows the wheat waiting by the 100 units); the horses waiting in its enclosure, up to 6 (the
# enclosure's own model: slot 0 horses 1-4, slot 1 horses 5-6). The slots carry wheat's code only to mark them held.
const RANCH_SACK_UNITS := 100
# The mares and the foal raised in its yard (owner 2026-12-02: "dodaj więcej koni zależnie od obłożenia"): one for
# any staff, two from a third of it, three from two thirds (slot 1, gdext `staffing` 0-100).
static func ranch_slots(units: Dictionary, staffing: int = 0) -> Vector4:
	var u := (STORE_GOODS.find("wheat") + 1) * 5
	var n := clampi(int(units.get("wheat", 0)) / RANCH_SACK_UNITS, 0, 4)
	var h := 0 if staffing <= 0 else clampi(1 + staffing * 3 / 100, 1, 3)
	return Vector4((u + n if n > 0 else 0) | ((u + h if h > 0 else 0) << 8), 0, 0, 0)

static func enclosure_slots(horses: int) -> Vector4:
	var u := (STORE_GOODS.find("wheat") + 1) * 5
	var a := clampi(horses, 0, 4)
	var b := clampi(horses - 4, 0, 2)
	return Vector4((u + a if a > 0 else 0) | ((u + b if b > 0 else 0) << 8), 0, 0, 0)

# The enclosure's tiles beside the 4x4 ranch on the side its rotation points to (core placement.cpp
# place_with_enclosure: 0 east, 1 south, 2 west, 3 north, by the ranch's first row or column, L-106) and its model's
# turn so that its gate (the model's west) faces the ranch: k quarters counter-clockwise from above take the
# model's -x to west, south, east, north.
static func enclosure_rect(x: int, y: int, rotation: int) -> Rect2i:
	match rotation:
		0: return Rect2i(x + 4, y, 3, 3)
		1: return Rect2i(x, y + 4, 3, 3)
		2: return Rect2i(x - 3, y, 3, 3)
	return Rect2i(x, y - 3, 3, 3)

static func enclosure_turn(rotation: int) -> int:
	return [0, 3, 2, 1][clampi(rotation, 0, 3)]

# The chariot works (docs/STYL-BUDOWLI.md ch. 47; S-008 eZeus echariotfactory.cpp shows its wood, its horses 1-4 and
# its chariots 1-4 by how many): the wood (slot 0, a stack a piece, 1-3), the finished chariots waiting for the
# stall (slot 1, 1-4), the horses led in (slot 2, 1-3); the core keeps wood and horses in pieces (fruit_units). The
# slots carry wood's code only to mark them held.
static func chariot_slots(units: Dictionary, loads: int) -> Vector4:
	var u := (STORE_GOODS.find("wood") + 1) * 5
	var w := clampi(int(units.get("wood", 0)), 0, 3)
	var c := clampi(loads, 0, 4)
	var h := clampi(int(units.get("horses", 0)), 0, 3)
	return Vector4((u + w if w > 0 else 0) | ((u + c if c > 0 else 0) << 8), u + h if h > 0 else 0, 0, 0)

# The trireme wharf (docs/STYL-BUDOWLI.md ch. 48; S-008 eZeus etriremewharf.cpp shows the trireme being built while
# it works): its timber (slot 0, a stack a load, 1-4) used up as her hull grows, the armour for her marines (slot 1,
# 1-4, used when she is launched), her stages on the slip (slot 2: 1 keel, 2 ribs, 3 planking, from how far she is
# built), slot 3 the finished trireme (the last quarter of the work); none once she is launched (output_loads 1,
# the core builds the next only when she is lost, naval.cpp). The core keeps wood and armour in pieces.
static func wharf_slots(units: Dictionary, loads: int, progress: float) -> Vector4:
	var w := (STORE_GOODS.find("wood") + 1) * 5
	var a := (STORE_GOODS.find("armor") + 1) * 5
	var stage := 0  # 0 none, 1-3 on the slip, 4 finished
	if loads == 0 and progress > 0.0:
		stage = clampi(1 + int(floor(progress * 4.0)), 1, 4)
	var wood := clampi(int(units.get("wood", 0)) - stage, 0, 4)
	var armour := clampi(int(units.get("armor", 0)), 0, 4)
	var low := (w + wood if wood > 0 else 0) | ((a + armour if armour > 0 else 0) << 8)
	var high := (w + stage if stage in [1, 2, 3] else 0) | ((w + 1 if stage == 4 else 0) << 8)
	return Vector4(low, high, 0, 0)

# The frigate wharf (ch. 48a) as the trireme wharf, and her orichalc for the Atlantean Fire (production.json
# optional_inputs, P:15-18): slot 5 the ingots waiting while it holds any, slot 4 the siphon on her finished on the
# slip (the orichalc goes into her fire when she is launched, core/src/husbandry.cpp).
static func frigate_slots(units: Dictionary, loads: int, progress: float) -> Vector4:
	var v := wharf_slots(units, loads, progress)
	var o := (STORE_GOODS.find("orichalc") + 1) * 5
	var has := int(units.get("orichalc", 0)) > 0
	var finished := loads == 0 and progress >= 0.75
	v.z = (o + 1 if has and finished else 0) | ((o + 1 if has else 0) << 8)
	return v

# A frigate at sea shows her siphon when her wharf gave her the fire (its units "atlantean_fire", naval.cpp).
static func ship_fire_slots(home_units: Dictionary) -> Vector4:
	var o := (STORE_GOODS.find("orichalc") + 1) * 5
	return Vector4(0, 0, o + 1 if int(home_units.get("atlantean_fire", 0)) > 0 else 0, 0)

static func corral_slots(loads: int, penned: int) -> Vector4:
	var v := crate_slots("meat", loads)
	var n := clampi(penned, 0, 3)
	v.y = (STORE_GOODS.find("meat") + 1) * 5 + n if n > 0 else 0
	return v

# The masonry shop (docs/STYL-BUDOWLI.md ch. 35): the block on its sleepers, 8 slabs when it comes in, a slab cut a
# month, a new block when 3 are left (doc 19; S-008 eZeus emasonryshop.cpp shows the block by the slabs left): the
# slabs over four on slot 0 (loads 0-4), counted from the shop's age while it works [ZAŁOŻENIE L-102: the core keeps
# no block, only 12 loads a year]; the dressed blocks waiting for the cart on slot 1 (loads 1-4).
const MASONRY_MONTH_DAYS := 16.0  # a month of 192 / 12 days
# The black marble workshop (ch. 44) shows its block and its polished blocks the same way (S-008 eBlackMarbleWorkshop
# is the masonry shop's mechanism): `good` "black_marble".
static func masonry_slots(loads: int, age_days: float, working: bool, good := "marble") -> Vector4:
	var u := (STORE_GOODS.find(good) + 1) * 5
	var over := 4 - int(age_days / MASONRY_MONTH_DAYS) % 5 if working else 4  # 8, 7, 6, 5, 4 slabs, then a new block
	var n := clampi(loads, 0, 4)
	return Vector4((u + over if over > 0 else 0) | ((u + n if n > 0 else 0) << 8), 0, 0, 0)

# The timber mill (docs/STYL-BUDOWLI.md ch. 36): the logs the lumberjacks brought and not yet made into a load, two a
# trip of 25 units (slot 0 trips 1-3; core/extraction.cpp, a load at every 100 units; S-008 eZeus
# eresourcecollectbuilding.cpp counts the raw timber in the mill), the sawn timber waiting for the cart on slot 1
# (loads 1-4, kExtractionStock).
const TIMBER_TRIP_UNITS := 25
static func timber_slots(units: Dictionary, loads: int) -> Vector4:
	return extraction_slots("wood", units, loads)

# The same for any building whose field workers bring 25 units a trip (core/extraction.cpp): the raw good under a
# load on slot 0 (trips 1-3, the units kept under the good's own name, raw_good), the loads waiting on slot 1 (1-4).
# The foundry (ch. 37): a basket of copper ore a trip, the ox-hide ingots of bronze a load; the refinery (ch. 45) the
# same with orichalc ore and ingots.
static func extraction_slots(good: String, units: Dictionary, loads: int) -> Vector4:
	var u := (STORE_GOODS.find(good) + 1) * 5
	var trips := clampi(int(units.get(good, 0)) / TIMBER_TRIP_UNITS, 0, 3)
	var n := clampi(loads, 0, 4)
	return Vector4((u + trips if trips > 0 else 0) | ((u + n if n > 0 else 0) << 8), 0, 0, 0)

# The mint (docs/STYL-BUDOWLI.md ch. 38): the silver the miners brought, a basket for each 75 units it holds (slot
# 0, 1-4; core/extraction.cpp, up to 300), and the flans and coins on the table while it holds enough for a
# striking (slot 1, 200 units: data/production.json silver_per_batch). The slots carry bronze's code only to mark
# them held: silver is no good of the storehouse.
const MINT_BASKET_UNITS := 75
const MINT_STRIKE_UNITS := 200
static func mint_slots(units: Dictionary) -> Vector4:
	var u := (STORE_GOODS.find("bronze") + 1) * 5
	var silver := int(units.get("silver", 0))
	var baskets := clampi(int(ceil(silver / float(MINT_BASKET_UNITS))), 0, 4)
	return Vector4((u + baskets if baskets > 0 else 0) | ((u + 1 if silver >= MINT_STRIKE_UNITS else 0) << 8), 0, 0, 0)

# The sculpture studio (docs/STYL-BUDOWLI.md ch. 39): the bronze brought for the work, a stack of ingots a load
# (slot 0, 1-4: data/production.json input_capacity), and the finished statues waiting for the cart (slot 1, 1-2).
static func sculpture_slots(input_loads: int, output_loads: int) -> Vector4:
	var low := 0
	if input_loads > 0:
		low |= (STORE_GOODS.find("bronze") + 1) * 5 + mini(input_loads, 4)
	if output_loads > 0:
		low |= ((STORE_GOODS.find("sculpture") + 1) * 5 + mini(output_loads, 2)) << 8
	return Vector4(low, 0, 0, 0)

# The armory (docs/STYL-BUDOWLI.md ch. 40): the bronze brought for the work, a stack of ingots a load (slot 0, up to
# 3, data/production.json input_capacity), the finished armour waiting for the cart, a helmet and a shield a load
# (slot 1, up to 4 shown).
static func armory_slots(input_loads: int, output_loads: int) -> Vector4:
	var low := 0
	if input_loads > 0:
		low |= (STORE_GOODS.find("bronze") + 1) * 5 + mini(input_loads, 3)
	if output_loads > 0:
		low |= ((STORE_GOODS.find("armor") + 1) * 5 + mini(output_loads, 4)) << 8
	return Vector4(low, 0, 0, 0)

# The growers' lodge's baskets (docs/STYL-BUDOWLI.md ch. 29): olives and grapes apart (husbandry.cpp, 100 units a
# load, up to 5 each): olives slot 0 loads 1-4 and slot 1 the fifth, grapes slots 2 and 3.
static func growers_slots(units: Dictionary) -> Vector4:
	var packed := [0, 0, 0, 0]
	for k in 2:
		var good: String = ["olives", "grapes"][k]
		var n := mini(int(units.get(good, 0)) / 100, 5)
		var u := (STORE_GOODS.find(good) + 1) * 5
		if n > 0:
			packed[k] |= u + mini(n, 4)
		if n >= 5:
			packed[k] |= (u + 1) << 8
	return Vector4(packed[0], packed[1], packed[2], packed[3])

# The olive press's stock (docs/STYL-BUDOWLI.md ch. 30): a basket of olives a load waiting to be pressed (up to 3,
# data/production.json input_capacity: slot 0) and an amphora of oil a load waiting for the cart (up to 4: slot 1).
# The winery (ch. 31) the same way: a basket of grapes a load (up to 3), an amphora of wine a load (up to 4).
static func press_slots(input_loads: int, output_loads: int, raw := "olives", made := "olive_oil") -> Vector4:
	var low := 0
	if input_loads > 0:
		low |= (STORE_GOODS.find(raw) + 1) * 5 + mini(input_loads, 3)
	if output_loads > 0:
		low |= ((STORE_GOODS.find(made) + 1) * 5 + mini(output_loads, 4)) << 8
	return Vector4(low, 0, 0, 0)

# An orange tree's fruit by its ripeness (core husbandry.cpp, 0-1; ch. 28): six stages as the reference's six
# images, bare, blossom, green, green and orange, orange, ripe and falling; slot 0 holds the stage.
# A sheep strolling and grazing about its tile (owner 2026-11-30: "losowy obrót oraz spacer owcy po identyfikatorze";
# docs/STYL-BUDOWLI.md ch. 32): two grazing spots up to 0.35 tile from its tile's middle and a cycle of 18-30 s from
# its id; it grazes at one spot (40 % of the cycle), walks to the other (10 %), grazes there, walks back, its head
# (the model's +x) the way it last walked. Returns (x, z offset in tiles, the turn about +Y). Presentation only.
static func sheep_pose(id: int, seconds: float) -> Vector3:
	var r := RandomNumberGenerator.new()
	r.seed = hash(id * 7919 + 17)
	var period := r.randf_range(18.0, 30.0)
	var a := Vector2(r.randf_range(-0.35, 0.35), r.randf_range(-0.35, 0.35))
	var b := Vector2(r.randf_range(-0.35, 0.35), r.randf_range(-0.35, 0.35))
	if a.distance_to(b) < 0.2:  # far enough apart to be seen walking
		b = -a if a.length() > 0.1 else Vector2(0.3, -0.2)
	var f := fposmod(seconds / period + r.randf(), 1.0)
	var at: Vector2
	var dir: Vector2
	if f < 0.4:
		at = a
		dir = a - b
	elif f < 0.5:
		at = a.lerp(b, smoothstep(0.0, 1.0, (f - 0.4) / 0.1))
		dir = b - a
	elif f < 0.9:
		at = b
		dir = b - a
	else:
		at = b.lerp(a, smoothstep(0.0, 1.0, (f - 0.9) / 0.1))
		dir = a - b
	return Vector3(at.x, at.y, atan2(-dir.y, dir.x))

# A sheep's fleece (docs/STYL-BUDOWLI.md ch. 32) by how far it has grown since the last shearing (gdext `fleece`,
# 0-1 of a year): 0 shorn (under a third), 1 grown half (under three quarters), 2 full; slot 0, as a tree's stage.
static func sheep_slots(fleece: float) -> Vector4:
	var stage := 0 if fleece < 0.34 else (1 if fleece < 0.75 else 2)
	return Vector4((stage + 1) * 5 + 1, 0, 0, 0)

# A goat's udder (docs/STYL-BUDOWLI.md ch. 33) by how far its milk has come since the last milking (gdext `fleece`,
# the same 0-1 of a year from AnimalState.days_to_ready): 0 milked (under a half), 1 full; slot 0.
static func goat_slots(milk: float) -> Vector4:
	var stage := 0 if milk < 0.5 else 1
	return Vector4((stage + 1) * 5 + 1, 0, 0, 0)

static func tree_slots(ripeness: float) -> Vector4:
	var stage := clampi(int(floor(clampf(ripeness, 0.0, 1.0) * 5.0 + 0.5)), 0, 5)
	return Vector4((stage + 1) * 5 + 1, 0, 0, 0)

# Buildings whose door (the model's south) looks at the nearest road, as a house's: of the turns that do, the id
# picks one (docs/STYL-BUDOWLI.md ch. 21: the works office's path runs from its door to the road).
const DOOR_TO_ROAD := ["maintenance_office", "watchpost", "infirmary", "boar_hunters_lodge", "hunting_lodge",
	"orange_tenders_lodge", "growers_lodge", "olive_press", "winery", "carding_shed", "dairy", "corral", "masonry_shop", "timber_mill", "foundry", "mint", "sculpture_studio", "armory", "observatory", "artisans_guild", "black_marble_workshop", "refinery", "horse_ranch", "chariot_factory", "tax_office", "college", "podium", "gymnasium", "drama_school", "theater", "bibliotheke", "university", "laboratory", "inventors_workshop", "museum", "elite_housing", "tower"]  # and the watch post (ch. 22), the infirmary (ch. 23); the tower (ch. 69)

# The agora and its stalls (docs/STYL-BUDOWLI.md ch. 18). An agora's model has its lanes along x and its road lane
# at x 4-6 m (the third lane); a turn by k quarters counter-clockwise from above takes the model's +x to east,
# north, west, south for k = 0, 1, 2, 3 and its +y (a stall's front) to south, east, north, west.
const AGORAS := ["common_agora", "grand_agora"]
const STALL_STORIES := {"food_vendor_stall": true, "fleece_vendor_stall": true, "oil_vendor_stall": true,
	"wine_vendor_stall": true, "arms_vendor_stall": true, "horse_trainer_stall": true, "chariot_vendor_stall": true}

# Lying 3 (or 5) wide and 6 long: the road lane on the third column from the west (k 0) or the east (k 2); lying 6
# long and 3 wide: on the third row from the north (k 3) or the south (k 1).
func agora_turn(x: int, y: int, w: int, h: int) -> int:
	if w <= h:
		return 0 if _road_at(x + 2, y) else 2
	return 3 if _road_at(x, y + 2) else 1  # k 3: the model's x 4-6 m on the third row from the north

# A stall faces its agora's road (the side of its 2 x 2 slot where a road of its own agora, `agora`, runs along;
# another street by the agora does not turn it) when that road lies on the camera's side (south, east). When it
# lies beyond (north, west), the stall turns its front to the camera and its awning to the road: an awning 2.25 m
# high would hide the counter and every good behind it from the camera, which looks from the south-east
# (docs/STYL-BUDOWLI.md ch. 18, the goods seen from above, ch. 14).
func stall_turn(x: int, y: int, agora: int = 0) -> int:
	var k := stall_road_side(x, y, agora)
	return k if k < 2 else k - 2

func stall_road_side(x: int, y: int, agora: int = 0) -> int:
	var sides := [[Vector2i(x, y + 2), Vector2i(x + 1, y + 2)], [Vector2i(x + 2, y), Vector2i(x + 2, y + 1)],
		[Vector2i(x, y - 1), Vector2i(x + 1, y - 1)], [Vector2i(x - 1, y), Vector2i(x - 1, y + 1)]]
	var any_road := -1
	for k in 4:
		for p in sides[k]:
			if _road_at(p.x, p.y):
				if agora != 0 and sim.get_tile(p.x, p.y)["building"] == agora:
					return k
				any_road = k if any_road < 0 else any_road
	return maxi(any_road, 0)

# The goods a stall shows (tools/blender/bo_asset.py Builder.GOODS): each it holds, each food on its own.
const STALL_GOODS := {"fleece": 1, "olive_oil": 2, "wine": 3, "armor": 4, "horses": 5, "wheat": 6, "carrots": 7,
	"onions": 8, "cheese": 9, "fish": 10, "urchins": 11, "pork": 12, "meat": 13, "oranges": 14, "chariot": 15}

static func stall_goods(units: Dictionary) -> int:
	var bits := 0
	for g in units:
		if units[g] > 0 and STALL_GOODS.has(g):
			bits |= 1 << STALL_GOODS[g]
			if STALL_GOODS[g] >= 6 and STALL_GOODS[g] <= 14:
				bits |= 1  # a food (wheat to oranges; the chariot, 15, is none)
	return bits

# A house takes the model of its level and story, else of its level, else of the highest level below it that has
# one; other buildings the model of their type.
# Other buildings with stories (docs/STYL-BUDOWLI.md ch. 5): picked from the id the same way, kept for good.
const BUILDING_STORIES := {"granary": ["timber", "stone", "crane"], "fountain": ["bowls", "dolphin", "amphora"],
	"storehouse": ["timber", "stone", "crane"], "food_vendor_stall": STALL_STORY_NAMES,
	"fleece_vendor_stall": STALL_STORY_NAMES, "oil_vendor_stall": STALL_STORY_NAMES, "wine_vendor_stall": STALL_STORY_NAMES,
	"arms_vendor_stall": STALL_STORY_NAMES, "horse_trainer_stall": STALL_STORY_NAMES,
	"wheat_farm": FARM_STORIES, "carrot_farm": FARM_STORIES, "onion_farm": FARM_STORIES,
	"maintenance_office": ["fire", "builders", "tools"], "watchpost": ["arms", "watchfire", "stocks"],
	"infirmary": ["herbs", "baths", "votives"], "boar_hunters_lodge": ["trophies", "kennel", "hides"],
	"hunting_lodge": ["trophies", "kennel", "hides"], "fishery": ["smoke", "shrine", "salt"],
	"urchin_quay": ["shrine", "shells", "sponges"], "orange_tenders_lodge": ["hera", "nursery", "cart"],
	"growers_lodge": ["athena", "dionysus", "pruning"], "olive_press": ["vats", "pithoi", "pomace"],
	"winery": ["dolia", "raisins", "dionysus"], "carding_shed": ["dyes", "loom", "athena"],
	"dairy": ["whey", "pan", "kids"], "corral": ["hera", "calf", "yoke"], "masonry_shop": ["capital", "stele", "atlas"],
	"timber_mill": ["wheel", "rib", "artemis"], "foundry": ["tripod", "moulds", "hephaestus"], "mint": ["owl", "scales", "hades"],
	"sculpture_studio": ["hephaestus", "bust", "mould"],
	"armory": ["panoply", "hephaestus", "spears"],
	"observatory": ["apollo", "sundial", "globe"],
	"artisans_guild": ["plans", "model", "tools"], "black_marble_workshop": ["obelisk", "inlay", "vessels"],
	"refinery": ["trident", "scales", "shell"], "horse_ranch": ["poseidon", "chariot", "harness"],
	"chariot_factory": ["prize", "wheels", "yokes"], "trireme_wharf": ["anchors", "altar", "sail"], "frigate_wharf": ["beacon", "shrine", "figurehead"], "palace": ["founder", "city", "patron"],
	"tax_office": ["abacus", "boards", "plouton"], "pier": ["hermes", "amphorae", "measures"],
	"trading_post": ["horse", "rugs", "kerykeion"], "college": ["athena", "scrolls", "klepsydra"], "podium": ["olive", "teacher", "tripod"], "gymnasium": ["loutron", "discus", "oil"], "drama_school": ["dionysus", "masks", "choregic"], "theater": ["dionysus", "masks", "mechane"], "stadium": ["apollo", "prizes", "judges"], "bibliotheke": ["scribe", "papyrus", "map"], "university": ["dioptra", "collection", "herbs"], "laboratory": ["screw", "clock", "organ"], "inventors_workshop": ["pump", "automaton", "hodometer"], "museum": ["ketos", "vases"],
	"baths": ["labrum", "shell", "towels"], "commemorative_monument": ["statue", "column", "trophy", "sphere", "lyre", "prow", "herald", "exedra", "rotunda"],
	"bird_bath": ["doves", "shells", "flowers"], "short_obelisk": ["waves", "sun", "coral"],
	"tall_obelisk": ["marble", "teal", "spiral"], "water_park": ["jets", "cascade", "lilies"],
	"shell_garden": ["scallop", "conch", "pearl"], "sundial": ["bowl", "floor", "ring"],
	"dolphin_sculpture": ["leap", "pair", "sphere"], "orrery": ["ring", "pool", "stars"], "spring": ["cleft", "shell", "steps"],
	"topiary": ["spirals", "tiers", "dolphin"], "stone_circle": ["lintels", "menhirs", "altar"],
	"column": ["doric", "ionic", "corinthian"], "park": ["olive", "cypress", "oleander"], "bench": ["laurel", "cypress", "pots"],
	"flower_garden": ["urn", "cypress", "well"], "gazebo": ["vine", "roses", "ivy"], "hedge_maze": ["herm", "cypress", "urn"],
	"fish_pond": ["lilies", "bridge", "island"],
	"cattle": ["brown", "black", "fawn"]}  # cattle: a cow's coat by its id; the bull its own model (_model_name)
# Buildings with no workers whose moving parts run while they stand: the palace's pennants fly while the city lives
# (STYL-BUDOWLI ch. 49), the baths' water runs (ch. 68), the fish pond's face ripples (ch. 70), the Atlantean bird basin,
# water garden, dolphins and spring run theirs and the orrery's stars turn (ch. 73-74).
const ALWAYS_WORKING := ["palace", "baths", "fish_pond", "bird_bath", "water_park", "dolphin_sculpture", "orrery", "spring",
	"pyramid_modest", "pyramid_standard", "pyramid_great", "pyramid_majestic", "altar_of_olympus"]  # eternal fires
const FARM_STORIES := ["old", "young", "wealthy"]
const STALL_STORY_NAMES := ["family", "foreign", "festive"]

# A boulevard's or an avenue's ornament tile (STYL-BUDOWLI ch. 71): its model built with the road to its east, turned
# to the road beside it (a turn by k quarters takes the model's direction d (0 N, 1 E, 2 S, 3 W) to d - k); along a
# road the two pieces take turns tile by tile, the same on both sides.
const STREET_STORIES := {"boulevard": ["column", "cypress"], "avenue": ["olive", "beds"]}

static func ornament_piece(type: String, at: Vector2i, road: Vector2i) -> Array:
	var d := road - at
	var w := 1 if d.x > 0 else (3 if d.x < 0 else (2 if d.y > 0 else 0))
	var along := at.y if w % 2 == 1 else at.x
	var stories: Array = STREET_STORIES[type]
	return [type + "_" + stories[posmod(along, stories.size())], posmod(1 - w, 4)]

# The Hero's Hall's model by the hero living in it (gdext `hero`, data/heroes.json ids; docs/STYL-BUDOWLI.md ch. 77):
# his statue on the pedestal; none yet, or one we have no statue for, the hall waiting with its tripod.
const HERO_STATUES := ["hercules", "achilles", "odysseus", "jason", "theseus", "perseus", "atalanta", "bellerophon"]

static func heros_hall_model(hero: String) -> String:
	return "heros_hall_" + hero if hero in HERO_STATUES else "heros_hall"

# The commemorative monument's story by what it was earned for (gdext `monument`, data/monuments.json ids; save v52;
# docs/STYL-BUDOWLI.md ch. 75). A monument from an older save has none: its story by its id, as before.
const MONUMENT_STORY := {"population": "sphere", "happiness": "exedra", "scholar": "lyre", "athlete": "column",
	"victory": "trophy", "conquest": "statue", "colony": "prow", "diplomacy": "herald", "god_statue": "statue",
	"hero": "statue", "games_host": "rotunda"}

static func building_story(type: String, id: int) -> String:
	var stories: Array = BUILDING_STORIES.get(type, [])
	return "" if stories.is_empty() else stories[(_house_bits(id) >> 5) % stories.size()]

# The Atlantean shrines (STYL-BUDOWLI ch. 79): the god on the pedestal is a model of its own, one per god and size
# (bo_shrine.statue_model), drawn over the shrine in its place; Poseidon for a shrine with no god (a save before v53).
const SHRINES := ["shrine_minor", "shrine_standard", "shrine_major"]

static func shrine_statue(type: String, god: String) -> String:
	return type + "_statue_" + (god if god != "" else "poseidon")

func _put_statue(node: Node3D, mi: MeshInstance3D, type: String, god: String) -> MeshInstance3D:
	var name := shrine_statue(type, god)
	var st: MeshInstance3D = node.get_node_or_null("Statue")
	if _model(name) == null:
		return st
	if st == null:
		st = MeshInstance3D.new()
		st.name = "Statue"
		node.add_child(st)
	if str(st.get_meta("piece_model", "")) != name:  # piece_model: _apply_lod gives it the far view too
		st.mesh = _view_mesh(name)
		st.material_override = _model_material(name)
		st.set_meta("piece_model", name)
	st.transform = mi.transform
	st.set_instance_shader_parameter("build", mi.get_instance_shader_parameter("build"))
	return st

func _model_name(type: String, house_level: int, id: int = 0, bull := false, house: Dictionary = {}) -> String:
	if type == "elite_housing":  # its plot, level and story, or the ruin its family left (elite_model)
		var elite := elite_model(house_level, int(house.get("population", 0)), bool(house.get("abandoned", false)), id)
		return elite if _model(elite) != null else type
	if bull and type == "cattle" and _model("cattle_bull") != null:  # the corral's bull (gdext `bull`, ch. 34)
		return "cattle_bull"
	if type == "hippodrome":  # a piece of the track by its neighbours (hippodrome_pieces)
		return "hippodrome_" + str(_hippodrome_pick(id)[0])
	if type in FORTS:  # a wall's piece by its neighbours; a tower of the city's culture; a story by a run of walls
		var at := Vector2i(int(house["x"]), int(house["y"])) if house.has("x") else fort_at(id)
		var fort := fort_model(type, id, wall_pick(_wall_near(at))[0] if type == "wall" else "", atlantean_city)
		return fort if _model(fort) != null else type
	if type in CROSSINGS:  # one model per length (tools/blender/bo_crossing.py)
		for c in crossing_tiles.values():
			if c[0] == id:
				return "%s_%d" % [type, c[2]]
		return type + "_1"
	if type == "heros_hall":  # the statue of the hero living in it, a tripod while it waits for one (gdext `hero`, ch. 77)
		var hall := heros_hall_model(String(house.get("hero", "")))
		return hall if _model(hall) != null else type
	if type == "commemorative_monument" and MONUMENT_STORY.has(String(house.get("monument", ""))):
		var mon: String = type + "_" + MONUMENT_STORY[String(house["monument"])]
		if _model(mon) != null:
			return mon
	if type != "common_housing":
		var story := building_story(type, id)
		return type + "_" + story if story != "" and _model(type + "_" + story) != null else type
	var story := house_story(id)
	for level in range(house_level + 1, 0, -1):
		if _model("common_housing_%d_%s" % [level, story]) != null:
			return "common_housing_%d_%s" % [level, story]
		if _model("common_housing_%d" % level) != null:
			return "common_housing_%d" % level
	return "common_housing_1"

func _model(name: String) -> Mesh:
	if not model_meshes.has(name):
		var path := models_dir + name + ".glb"
		var mesh: Mesh = null
		if ResourceLoader.exists(path):
			var scene: Node = (load(path) as PackedScene).instantiate()
			for n in scene.find_children("*", "MeshInstance3D", true, false):
				mesh = (n as MeshInstance3D).mesh
				break
			scene.free()
		model_meshes[name] = mesh
	return model_meshes[name]

# The mesh for the camera's distance: the far view where a house has one.
func _view_mesh(name: String) -> Mesh:
	if not lod_close and _model(name + "_lod1") != null:
		return _model(name + "_lod1")
	return _model(name)

# The zoom crossed the line: every modelled building takes the mesh of its view.
func _apply_lod() -> void:
	var close := cam.size <= LOD_CLOSE_SIZE
	if close == lod_close:
		return
	lod_close = close
	for id in building_nodes:
		var node: Node3D = building_nodes[id]
		if node.has_meta("model"):
			(node.get_node("Model") as MeshInstance3D).mesh = _view_mesh(node.get_meta("model"))
		for c in node.get_children():  # a boulevard's or an avenue's pieces
			if c.has_meta("piece_model"):
				(c as MeshInstance3D).mesh = _view_mesh(c.get_meta("piece_model"))
	for i in roadblock_nodes:
		var mi: MeshInstance3D = roadblock_nodes[i]
		mi.mesh = _view_mesh(mi.get_meta("model"))

# A building going up: its phase from the exact time since it was placed (4 game days, O-005).
func _grow(mi: MeshInstance3D, placed_day: float) -> float:
	var done := clampf((sim.get_tick() / float(TICKS_PER_DAY) - placed_day) / BUILD_VISUAL_DAYS, 0.02, 1.0)
	mi.set_instance_shader_parameter("build", done)
	var enc := mi.get_parent().get_node_or_null("Enclosure") if mi.get_parent() != null else null
	if enc != null:  # the horse ranch's enclosure goes up with it
		enc.set_instance_shader_parameter("build", done)
	var god := mi.get_parent().get_node_or_null("Statue") if mi.get_parent() != null else null
	if god != null:  # a shrine's god goes up with it
		god.set_instance_shader_parameter("build", done)
	return done

func _grow_young() -> void:
	for id in young.keys():
		var node: Node3D = building_nodes.get(id)
		if node == null or not node.has_node("Model") or _grow(node.get_node("Model"), young[id]) >= 1.0:
			young.erase(id)

func _building_material() -> ShaderMaterial:
	if building_material == null:
		building_material = ShaderMaterial.new()
		building_material.shader = load("res://shaders/building.gdshader")
	return building_material

# A building's look from the core's state (docs/ASSETY.md "Parametry budynku"): the building phase and the
# weathering from its age, damage from the collapse counter, the fire's phase, the moving parts while it works.
func _set_look(mi: MeshInstance3D, b: Dictionary) -> void:
	var days: float = b.get("age_days", 0)
	mi.set_instance_shader_parameter("build", clampf(days / BUILD_VISUAL_DAYS, 0.0, 1.0))
	if b.has("sanctuary_loads_total"):  # a sanctuary: its building phase from the loads built in (sanctuary_build)
		mi.set_instance_shader_parameter("build", sanctuary_build(b))
	mi.set_instance_shader_parameter("age", clampf(days / AGE_FULL_DAYS, 0.0, 1.0))
	var risk: float = b.get("damage_risk", 0) / 960.0  # of the threshold (data/risks.json)
	mi.set_instance_shader_parameter("damage", 3.0 if risk >= 0.9 else (2.0 if risk >= 0.7 else (1.0 if risk >= 0.4 else 0.0)))
	var burning: int = b.get("burning_days", 0)
	var phase := 0.0 if burning == 0 else (1.0 if burning > 21 else (2.0 if burning > 10 else 3.0))  # 32 days a fire
	mi.set_instance_shader_parameter("fire", phase)
	mi.set_instance_shader_parameter("working", 1.0 if b.get("workers", 0) > 0 or b.get("type", "") in ALWAYS_WORKING else 0.0)
	var held := 15  # not a house: every prop shows
	if b.has("house_goods"):  # food, fleece, olive oil, wine, armour, horses (data.h HouseGood): the props it holds
		held = 0
		var stock: Array = b["house_goods"]
		for g in mini(stock.size(), 6):  # and armour, horses (an elite house's)
			held |= (1 << g) if stock[g] > 0 else 0
	if b.has("growth"):  # a farm: its plots sown and the crop's stage (docs/STYL-BUDOWLI.md ch. 19)
		mi.set_instance_shader_parameter("store", farm_slots(b["growth"], b.get("staffing", 0)))
	if b.has("stall_units"):  # a stall: what it has to sell (Z:70-72)
		held = stall_goods(b["stall_units"])
	mi.set_instance_shader_parameter("goods", float(held))
	if b.has("output_loads") and b.get("type", "") == "boar_hunters_lodge":  # its meat cart: a side a finished load
		mi.set_instance_shader_parameter("store", store_slots({"pork": b["output_loads"]}, ["pork"]))
	if b.has("boat") and b.get("type", "") == "fishery":  # its boat and its catch
		mi.set_instance_shader_parameter("store", fishery_slots(int(b["boat"]), int(b.get("output_loads", 0)),
			float(b.get("boat_progress", 0.0))))
	if b.has("output_loads") and b.get("type", "") == "orange_tenders_lodge":  # its crates of oranges
		mi.set_instance_shader_parameter("store", crate_slots("oranges", int(b["output_loads"])))
	if b.has("output_loads") and b.get("type", "") == "olive_press":  # its olives in and its oil out
		mi.set_instance_shader_parameter("store", press_slots(int(b.get("input_loads", 0)), int(b["output_loads"])))
	if b.has("output_loads") and b.get("type", "") == "winery":  # its grapes in and its wine out
		mi.set_instance_shader_parameter("store", press_slots(int(b.get("input_loads", 0)), int(b["output_loads"]),
			"grapes", "wine"))
	if b.has("fruit_units") and b.get("type", "") == "growers_lodge":  # its baskets of olives and grapes
		mi.set_instance_shader_parameter("store", growers_slots(b["fruit_units"]))
	if b.has("fleece") and b.get("type", "") == "sheep":  # its fleece, shorn to full
		mi.set_instance_shader_parameter("store", sheep_slots(float(b["fleece"])))
	if b.has("output_loads") and b.get("type", "") == "carding_shed":  # its bales of fleece (up to 5)
		mi.set_instance_shader_parameter("store", crate_slots("fleece", int(b["output_loads"])))
	if b.has("fleece") and b.get("type", "") == "goat":  # its udder, milked or full
		mi.set_instance_shader_parameter("store", goat_slots(float(b["fleece"])))
	if b.has("output_loads") and b.get("type", "") == "corral":  # its haunches of beef, its cows in the pen
		mi.set_instance_shader_parameter("store", corral_slots(int(b["output_loads"]), int(b.get("penned", 0))))
	if b.has("output_loads") and b.get("type", "") == "masonry_shop":  # its block slab by slab, its marble waiting
		mi.set_instance_shader_parameter("store", masonry_slots(int(b["output_loads"]), float(b.get("age_days", 0)),
			int(b.get("workers", 0)) > 0))
	if b.has("output_loads") and b.get("type", "") == "black_marble_workshop":  # its block, its polished blocks
		mi.set_instance_shader_parameter("store", masonry_slots(int(b["output_loads"]), float(b.get("age_days", 0)),
			int(b.get("workers", 0)) > 0, "black_marble"))
	if b.has("output_loads") and b.get("type", "") == "timber_mill":  # its logs brought in, its sawn timber waiting
		mi.set_instance_shader_parameter("store", timber_slots(b.get("fruit_units", {}), int(b["output_loads"])))
	if b.has("output_loads") and b.get("type", "") == "chariot_factory":  # its wood, horses and chariots
		mi.set_instance_shader_parameter("store", chariot_slots(b.get("fruit_units", {}), int(b["output_loads"])))
	if b.has("output_loads") and b.get("type", "") == "trireme_wharf":  # her timber, armour and stages on the slip
		mi.set_instance_shader_parameter("store", wharf_slots(b.get("fruit_units", {}), int(b["output_loads"]),
			float(b.get("make_progress", 0.0))))
	if b.has("output_loads") and b.get("type", "") == "frigate_wharf":  # as the trireme wharf, and her orichalc
		mi.set_instance_shader_parameter("store", frigate_slots(b.get("fruit_units", {}), int(b["output_loads"]),
			float(b.get("make_progress", 0.0))))
	if b.has("output_loads") and b.get("type", "") == "horse_ranch":  # its wheat in sacks (the horses: the enclosure)
		mi.set_instance_shader_parameter("store", ranch_slots(b.get("fruit_units", {}), int(b.get("staffing", 0))))
	if b.has("output_loads") and b.get("type", "") == "refinery":  # its ore brought in, its orichalc waiting
		mi.set_instance_shader_parameter("store", extraction_slots("orichalc", b.get("fruit_units", {}), int(b["output_loads"])))
	if b.has("output_loads") and b.get("type", "") == "foundry":  # its ore brought in, its bronze waiting
		mi.set_instance_shader_parameter("store", extraction_slots("bronze", b.get("fruit_units", {}), int(b["output_loads"])))
	if b.has("fruit_units") and b.get("type", "") == "mint":  # its silver brought in, its flans while it can strike
		mi.set_instance_shader_parameter("store", mint_slots(b["fruit_units"]))
	if b.has("output_loads") and b.get("type", "") == "armory":  # its bronze in, its armour waiting
		mi.set_instance_shader_parameter("store", armory_slots(int(b.get("input_loads", 0)), int(b["output_loads"])))
	if b.has("output_loads") and b.get("type", "") == "sculpture_studio":  # its bronze in, its statues waiting
		mi.set_instance_shader_parameter("store", sculpture_slots(int(b.get("input_loads", 0)), int(b["output_loads"])))
	if b.has("output_loads") and b.get("type", "") == "dairy":  # its pairs of cheese wheels (up to 5)
		mi.set_instance_shader_parameter("store", crate_slots("cheese", int(b["output_loads"])))
	if b.has("ripeness") and b.get("type", "") in ["orange_tree", "olive_tree", "grapevine"]:  # its fruit
		mi.set_instance_shader_parameter("store", tree_slots(float(b["ripeness"])))
	if b.has("output_loads") and b.get("type", "") == "urchin_quay":  # its baskets of urchins
		mi.set_instance_shader_parameter("store", urchin_slots(int(b["output_loads"])))
	if b.has("fruit_units") and b.get("type", "") == "hunting_lodge":  # its cart: venison and pork apart
		mi.set_instance_shader_parameter("store", lodge_slots(b["fruit_units"]))
	if b.has("stock_loads") and b.get("type", "") in ["granary", "storehouse", "pier", "trading_post"]:
		var order: Array = FOOD_ORDER if b["type"] == "granary" else (PIER_ORDER if b["type"] in ["pier", "trading_post"] else STOREHOUSE_ORDER)
		mi.set_instance_shader_parameter("store", store_slots(b["stock_loads"], order))

# A granary's 8 bins (doc 19: 8 slots x 4 loads; owner, 2026-11-28: every food visible from above, a fixed order):
# the foods in the order of data/goods.json, each in as many slots as its loads need (4 a slot), the last of
# them part full. Packed for building.gdshader's `store`: per slot 6 bits, (food + 1) x 5 + loads, 4 slots a
# float. The core keeps loads per food only; which bin is which is the presentation's, the same every day.
const FOOD_ORDER := ["wheat", "carrots", "onions", "cheese", "fish", "urchins", "pork", "meat", "oranges"]
const STORE_SLOTS := 8

# The storehouse's goods (data/goods.json, those it keeps; wheat only for the horses, Z:68), in that order; a
# sculpture takes a whole slot (doc 19). Their codes in the shader follow the granary's foods.
const STOREHOUSE_ORDER := ["wheat", "olives", "grapes", "fleece", "olive_oil", "wine", "marble", "wood", "bronze",
	"sculpture", "armor", "orichalc", "black_marble"]
const STORE_GOODS := ["wheat", "carrots", "onions", "cheese", "fish", "urchins", "pork", "meat", "oranges", "olives",
	"grapes", "fleece", "olive_oil", "wine", "marble", "wood", "bronze", "sculpture", "armor", "orichalc", "black_marble"]
# The trade pier's 8 bays (tools/blender/bo_pier.py, docs/STYL-BUDOWLI.md ch. 53; data/trade.json: 32 loads, 8 slots
# of 4, L-105): whatever its ship brought or waits for the next, food and goods alike; the foods first, then the goods. The trading post (bo_trading.py, ch. 54) keeps its 8 bays the same way.
const PIER_ORDER := STORE_GOODS

# A farm's five plots (tools/blender/bo_farm.py; S-008, eZeus eFarmBase::getOverlays): 1 + 4 x the staff's share of
# them sown, the rest fallow; a sown plot shows the crop's stage, 0 just tilled to 5 ripe, from the farm's growth
# since its harvest (the core's progress, a full year at full staff). Packed as the stores' slots: (stage + 1) x 5 +
# 1, the fallow ones stage 6.
const FARM_PLOTS := 5
const FARM_FALLOW := 6

static func farm_slots(growth: float, staffing: int) -> Vector4:
	var sown := clampi(roundi(1.0 + 4.0 * clampf(staffing / 100.0, 0.0, 1.0)), 0, FARM_PLOTS)
	var stage := clampi(roundi(clampf(growth, 0.0, 1.0) * 5.0), 0, 5)
	var packed := [0, 0, 0, 0]
	for slot in FARM_PLOTS:
		var v := ((stage if slot < sown else FARM_FALLOW) + 1) * 5 + 1
		packed[slot / 2] |= v << (8 * (slot % 2))
	return Vector4(packed[0], packed[1], packed[2], packed[3])

# The expansion's hunting lodge keeps venison and pork apart (wildlife.cpp, 100 units a load): its cart's rows,
# venison in slot 0 and pork in slot 1, 4 loads each at most (docs/STYL-BUDOWLI.md ch. 24).
static func lodge_slots(units: Dictionary) -> Vector4:
	var packed := [0, 0, 0, 0]
	for slot in 2:
		var good: String = ["meat", "pork"][slot]
		var n := mini(int(units.get(good, 0)) / 100, 4)
		if n > 0:
			packed[0] |= ((STORE_GOODS.find(good) + 1) * 5 + n) << (8 * slot)
	return Vector4(packed[0], packed[1], packed[2], packed[3])

static func store_slots(loads: Dictionary, order: Array = FOOD_ORDER) -> Vector4:
	var packed := [0, 0, 0, 0]
	var slot := 0
	for g in order:
		var n: int = loads.get(g, 0)
		var per := 1 if g == "sculpture" else 4
		while n > 0 and slot < STORE_SLOTS:
			var here := mini(n, per)
			packed[slot / 2] |= ((STORE_GOODS.find(g) + 1) * 5 + here) << (8 * (slot % 2))
			n -= here
			slot += 1
	return Vector4(packed[0], packed[1], packed[2], packed[3])

# Daily: every modelled building follows its state; a house that changed its level changes its model.
func _update_looks() -> void:
	for b in sim.get_buildings():
		var node: Node3D = building_nodes.get(b["id"])
		if node != null and (b["type"] in STREET_STORIES or b["type"] == "column"):  # a street's pieces, a column's arches
			# age with it
			for c in node.get_children():
				if c.has_meta("piece_model"):
					_set_look(c, b)
		if node == null or not node.has_meta("model"):
			continue
		var mi: MeshInstance3D = node.get_node("Model")
		var name := _model_name(b["type"], b.get("house_level", 0), b["id"], b.get("bull", false), b)
		if name != node.get_meta("model") and _model(name) != null:
			mi.mesh = _view_mesh(name)
			mi.material_override = _model_material(name)
			node.set_meta("model", name)
		_set_look(mi, b)
		var enc: MeshInstance3D = node.get_node_or_null("Enclosure")
		if enc != null:  # the horse ranch's enclosure: its state as the ranch's, the horses waiting in it
			_set_look(enc, b)
			enc.set_instance_shader_parameter("store", enclosure_slots(int(b.get("output_loads", 0))))
		if b["type"] in SHRINES:  # its god (a save before v53 gets one only now) in the shrine's state
			var god_mi := _put_statue(node, mi, b["type"], String(b.get("dedication", "")))
			if god_mi != null:
				_set_look(god_mi, b)
		if young.has(b["id"]):
			_grow(mi, young[b["id"]])  # the day's coarse phase gives way to the exact one

# A monument as a stepped pyramid: `built` of its `levels` layers, each a tile narrower on every side (S-008);
# a bare site shows its foundation only.
func _add_layers(node: Node3D, e: Dictionary, mat: StandardMaterial3D) -> void:
	var levels: int = e["levels"]
	var built: int = e.get("built", 0)
	for k in maxi(built, 1):
		var inset: float = minf(k, (minf(e["width"], e["height"]) - 1.0) / 2.0)
		var mesh := MeshInstance3D.new()
		var box := BoxMesh.new()
		var h := 0.8 if built > 0 else 0.06
		box.size = Vector3(e["width"] - 2.0 * inset - 0.15, h, e["height"] - 2.0 * inset - 0.15)
		var layer_mat := StandardMaterial3D.new()  # each layer a shade lighter: the steps read in flat light
		layer_mat.albedo_color = mat.albedo_color.darkened(0.25).lightened(0.12 * k)
		box.material = layer_mat
		mesh.mesh = box
		mesh.position = Vector3(e["x"] + e["width"] / 2.0, h / 2.0 + 0.8 * k, e["y"] + e["height"] / 2.0)
		node.add_child(mesh)
	node.set_meta("levels_shown", built if built <= levels else levels)

# Daily: a monument's layers follow its building (presentation only).
func _update_monuments() -> void:
	for b in sim.get_buildings():
		if not b.get("monument", false) or not building_nodes.has(b["id"]):
			continue
		if _model(b["type"]) != null:  # its model shows the loads built in as its building phase (sanctuary_build)
			continue
		var total: int = maxi(b["sanctuary_loads_total"], 1)
		var levels: int = b["monument_levels"]
		var built: int = levels if b["sanctuary_complete"] else int(levels * (total - b["sanctuary_loads_needed"]) / total)
		var node: Node3D = building_nodes[b["id"]]
		if node.get_meta("levels_shown", -1) == built:
			continue
		var e: Dictionary = node.get_meta("placed", {}).duplicate()
		e["levels"] = levels
		e["built"] = built
		node.queue_free()
		building_nodes.erase(b["id"])
		_add_building(e)

# The race (P:14; presentation only, as in eZeus): while the track races, its horses run round the loop of
# stade centres; the core keeps only how many there are.
var race_loop: Array = []  # Vector3 centres of the stades in track order
var race_horses: Array = []  # MeshInstance3D
var race_t := 0.0

func _update_race() -> void:
	var sc: Dictionary = sim.get_scenario()
	var n: int = mini(int(sc.get("hippodrome_horses", 0)), 24) if sc.get("hippodrome_working", 0) > 0 else 0
	if n == race_horses.size() and (n == 0 or race_loop.size() == int(sc["hippodrome_stades"])):
		return
	for h in race_horses:
		h.queue_free()
	race_horses.clear()
	race_loop.clear()
	if n == 0:
		return
	var stades := []
	for b in sim.get_buildings():
		if b["type"] == "hippodrome":
			stades.append(Vector2i(b["x"], b["y"]))
	var order := [stades[0]]
	while order.size() < stades.size():
		var last: Vector2i = order[-1]
		var next = stades.filter(func(s): return not order.has(s) and absi(s.x - last.x) + absi(s.y - last.y) == 4 \
			and (s.x == last.x or s.y == last.y))
		if next.is_empty():
			break
		order.append(next[0])
	for s in order:
		race_loop.append(Vector3(s.x + 2.0, 0.3, s.y + 2.0))
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.45, 0.28, 0.12)
	for i in n:
		var horse := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(0.6, 0.35, 0.25)
		box.material = mat
		horse.mesh = box
		add_child(horse)
		race_horses.append(horse)

func _run_race(delta: float) -> void:
	if race_horses.is_empty() or race_loop.size() < 2:
		return
	race_t += delta * 0.8  # stades a second
	var m := race_loop.size()
	for i in race_horses.size():
		var p := fmod(race_t + float(i) * m / race_horses.size(), m)
		var a: Vector3 = race_loop[int(p) % m]
		var b: Vector3 = race_loop[(int(p) + 1) % m]
		race_horses[i].position = a.lerp(b, p - floorf(p)) + Vector3(0, 0, 0.6 if i % 2 else -0.6)

# A crosswalk was built (P:14): true when the tile lies on a stade, whose piece then changes (_redraw_hippodrome).
func _redraw_track_at(x: int, y: int) -> bool:
	var id: int = sim.get_tile(x, y)["building"]
	if id == 0 or not building_nodes.has(id):
		return false
	return building_nodes[id].get_meta("placed", {}).get("building_type", "") == "hippodrome"

# The city's fortifications (tools/blender/bo_walls.py, docs/STYL-BUDOWLI.md ch. 69; Z:145-147, L-117). A wall is a
# 2 x 2 m piece on one tile, picked by which of its four neighbours hold a wall, tower or gatehouse (they join it edge
# to edge). A model's own layout (bo_walls.PIECES): "post" none, "end" west, "straight" west and east, "corner" south
# and west, "tee" east, south and west, "cross" all four; a turn by k quarters (CCW from above, as _place_model)
# takes the model's direction d (0 N, 1 E, 2 S, 3 W) to d - k. `near` the four directions' flags, N E S W.
# Returns [piece, turn].
const FORTS := ["wall", "tower", "gatehouse"]
const WALL_PIECES := {"post": [], "end": [3], "straight": [1, 3], "corner": [2, 3], "tee": [1, 2, 3], "cross": [0, 1, 2, 3]}
const WALL_DIRS := [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)]
const FORT_STORIES := ["new", "patched", "ivy"]

static func wall_pick(near: Array) -> Array:
	var n := 0
	for d in 4:
		n += 1 if near[d] else 0
	for piece in WALL_PIECES:
		var dirs: Array = WALL_PIECES[piece]
		if dirs.size() != n:
			continue
		for k in 4:
			var ok := true
			for d in dirs:
				ok = ok and near[(d - k + 4) % 4]
			if ok:
				return [piece, k]
	return ["post", 0]

# A wall's story by a run of six (ids follow the drag, so a stretch keeps its look); a tower's and a gate's by its id.
# Atlantis's towers and gates have their own models (blue-grey stone, turquoise roofs, orichalc; the tower's fire
# siphons, P:18).
static func fort_model(type: String, id: int, piece: String, atlantean: bool) -> String:
	var story: String = FORT_STORIES[(_house_bits(floori(id / 6.0) if type == "wall" else id) >> 5) % FORT_STORIES.size()]
	if type == "wall":
		return "wall_%s_%s" % [piece, story]
	if atlantean:  # a tower or a gate of Atlantis
		return type + "_atlantean_" + story
	return type + "_" + story

# The gatehouse is built 5 x 3 with its road north-south through its middle (core fortifications.cpp place_gatehouse,
# rotation 0/2); turned 3 x 5 its road runs west-east, the model a quarter turn.
static func gate_turn(rotation: int) -> int:
	return rotation % 2

func _wall_near(at: Vector2i) -> Array:
	var near: Array = []
	for d in WALL_DIRS:
		near.append(fort_tiles.has(at + d))
	return near

func fort_at(id: int) -> Vector2i:
	for at in fort_tiles:
		if fort_tiles[at] == id:
			return at
	return Vector2i(-99, -99)

# A wall, tower or gate came or went: its tiles leave the map of forts (`gone`) and the walls beside them are noted.
func _fort_changed(e: Dictionary, dirty: Dictionary, gone := false) -> void:
	for y in range(e["y"] - 1, e["y"] + e["height"] + 1):
		for x in range(e["x"] - 1, e["x"] + e["width"] + 1):
			dirty[Vector2i(x, y)] = true
	if gone:
		for y in range(e["y"], e["y"] + e["height"]):
			for x in range(e["x"], e["x"] + e["width"]):
				if fort_tiles.get(Vector2i(x, y), -1) == int(e["id"]):
					fort_tiles.erase(Vector2i(x, y))

# The arch joining two columns side by side (Z:154; tools/blender/bo_aesthetics.py build_arch, STYL-BUDOWLI ch. 76):
# one model from the west column's middle to the east one's, turned a quarter for a pair north and south.
const ARCH_MODEL := "column_arch"

# Every pair of neighbouring columns: [the west (or north) one's tile, 0 east or 1 south], from {tile: id}.
static func arch_pairs(columns: Dictionary) -> Array:
	var out := []
	for at in columns:
		for d in 2:
			if columns.has(at + (Vector2i(1, 0) if d == 0 else Vector2i(0, 1))):
				out.append([at, d])
	return out

# The arch's place from its west (north) column's tile: its model runs along x from that tile's middle, so a pair
# north and south turns it a quarter clockwise seen from above (x to +z) about that middle.
static func arch_transform(at: Vector2i, d: int) -> Transform3D:
	var basis := Basis(Vector3.UP, -PI / 2.0 if d == 1 else 0.0)
	return Transform3D(basis, Vector3(at.x + 0.5, 0, at.y + 0.5) - basis * Vector3(0.5, 0, 0.5))

# The arches set again: each hangs on its west (north) column's node, so it goes with that column; the other
# column's going is a column event too, which brings us here.
func _redraw_arches() -> void:
	if _model(ARCH_MODEL) == null:
		return
	var columns := {}
	for id in building_nodes:
		var node: Node3D = building_nodes[id]
		for c in node.get_children():
			if c.has_meta("arch_with"):
				node.remove_child(c)
				c.queue_free()
		var e: Dictionary = node.get_meta("placed", {})
		if e.get("building_type", "") == "column":
			columns[Vector2i(int(e["x"]), int(e["y"]))] = id
	for p in arch_pairs(columns):
		var other: Vector2i = p[0] + (Vector2i(1, 0) if p[1] == 0 else Vector2i(0, 1))
		var am := MeshInstance3D.new()
		am.mesh = _view_mesh(ARCH_MODEL)
		am.material_override = _model_material(ARCH_MODEL)
		am.transform = arch_transform(p[0], p[1])
		am.set_meta("piece_model", ARCH_MODEL)  # its far view swapped and its look set as a street's pieces
		am.set_meta("arch_with", columns[other])
		building_nodes[columns[p[0]]].add_child(am)
		_set_look(am, {"age_days": building_nodes[columns[p[0]]].get_meta("placed", {}).get("age_days", 0), "type": "column"})

# The walls on the noted tiles drawn again with their new pieces.
func _redraw_walls(tiles: Dictionary) -> void:
	var ids := {}
	for at in tiles:
		var id: int = fort_tiles.get(at, -1)
		if id >= 0 and building_nodes.has(id) and building_nodes[id].get_meta("placed", {}).get("building_type", "") == "wall":
			ids[id] = true
	for id in ids:
		var e: Dictionary = building_nodes[id].get_meta("placed", {})
		if building_nodes[id].get_meta("model", "") == _model_name("wall", 0, id, false, e):
			if building_nodes[id].has_node("Model"):
				_place_model(building_nodes[id].get_node("Model"), e)
			continue
		building_nodes[id].queue_free()
		building_nodes.erase(id)
		_add_building(e)

# Every stade drawn again: a stade placed or removed changes its neighbours' pieces, a crosswalk its own.
func _redraw_hippodrome() -> void:
	hippodrome_cache.clear()
	hippodrome_bridges.clear()
	for id in building_nodes.keys():
		var e: Dictionary = building_nodes[id].get_meta("placed", {})
		if e.get("building_type", "") == "hippodrome":
			building_nodes[id].queue_free()
			building_nodes.erase(id)
			_add_building(e)

# The hippodrome's pieces (tools/blender/bo_hippodrome.py, docs/STYL-BUDOWLI.md ch. 66; P:13-14, L-127). Each stade is a
# 4 x 4 piece; its model by its neighbours (edge to edge, as core hippodrome.cpp `joined`): two side by side make a
# corner (its arc's centre between them), else a straight. A model's own layout: the straight runs west-east with its
# stands south, the corner has its neighbours west and south (its stands north-east); a turn by k quarters (CCW from
# above, as _place_model) takes a direction d (0 N, 1 E, 2 S, 3 W) to d - k. A straight turns its stands away from the
# loop's inside (a probe beside it tested against the polygon of the stades' middles; without a closed loop, away from
# their mean). The first straight by id carries the finish line; a straight with road tiles (core crosswalk.cpp: a
# column across an east-west stade, a row across a north-south one) shows `crosswalk_<k>`, k the model's column.
# `stades` the stades' first tiles in id order, `roads` the road tiles on them (Vector2i -> true).
# Returns Vector2i stade -> [piece, turn]. A corner whose loop bends inward keeps its stands outside its arc.
const HIPPODROME_DIRS := [Vector2i(0, -4), Vector2i(4, 0), Vector2i(0, 4), Vector2i(-4, 0)]
var hippodrome_cache := {}  # building id -> [piece, turn], emptied by _redraw_hippodrome
var hippodrome_bridges := {}  # a crosswalk's road tile -> [its stade's first tile, the stade's turn]

# The crosswalk's footbridge (tools/blender/bo_hippodrome.py deck_z, ch. 66): up 11 steps from the infield's edge over
# 1.43 m, the deck at 2.15 m over the walls and the sand, down through the rows; `y` metres across the model from its
# infield side, the height in tiles.
const CROSSWALK_DECK := 2.15
const CROSSWALK_STAIR := 1.43

static func crosswalk_deck(y: float) -> float:
	var run := minf(y - 0.02, 7.98 - y)
	return (CROSSWALK_DECK if run >= CROSSWALK_STAIR else maxf(0.0, CROSSWALK_DECK * run / CROSSWALK_STAIR)) / 2.0

# A point `p` (tiles) in the model's own metres on the stade at `origin` turned `turn` quarters (as _place_model: a
# turn takes the model's east to north): the inverse turn about the stade's middle.
static func hippodrome_local(p: Vector2, origin: Vector2i, turn: int) -> Vector2:
	var d := p - Vector2(origin.x + 2.0, origin.y + 2.0)
	for i in posmod(turn, 4):
		d = Vector2(-d.y, d.x)
	return (d + Vector2(2.0, 2.0)) * 2.0

static func hippodrome_pieces(stades: Array, roads: Dictionary) -> Dictionary:
	var out := {}
	var loop := hippodrome_loop(stades)
	var poly: Array = loop.map(func(s): return Vector2(s.x + 2.0, s.y + 2.0))
	var mean := Vector2.ZERO
	for s in stades:
		mean += Vector2(s.x + 2.0, s.y + 2.0) / float(stades.size())
	var finish := true
	for s in stades:
		var near: Array = []
		for d in 4:
			if stades.has(s + HIPPODROME_DIRS[d]):
				near.append(d)
		if near.size() == 2 and (near[1] - near[0]) % 2 == 1:
			var a: int = near[0] if near[1] == near[0] + 1 else near[1]  # the pair's first, clockwise
			out[s] = ["corner", posmod(2 - a, 4)]
			continue
		var along_x: bool = near.is_empty() or near.has(1) or near.has(3)
		var side := 2 if along_x else 1  # the stands: south or east, else north or west
		var mid := Vector2(s.x + 2.0, s.y + 2.0)
		var probe := mid + (Vector2(0.017, 1.0) if along_x else Vector2(1.0, 0.013))
		var inside: bool = _inside(probe, poly) if poly.size() >= 4 else (probe - mean).length() < (mid - mean).length()
		if inside:
			side = (side + 2) % 4
		var turn := posmod(2 - side, 4)
		var cross := -1
		for c in 4:
			if roads.has(s + (Vector2i(c, 0) if along_x else Vector2i(0, c))):
				cross = c
		if cross >= 0:
			out[s] = ["crosswalk_%d" % (cross if turn == 0 or turn == 3 else 3 - cross), turn]
		else:
			out[s] = ["finish" if finish else "straight", turn]
			finish = false
	return out

# The stades in order along the track from the first, or [] when they do not make one closed loop.
static func hippodrome_loop(stades: Array) -> Array:
	if stades.size() < 4:
		return []
	var order: Array = [stades[0]]
	while order.size() < stades.size():
		var last: Vector2i = order[-1]
		var next: Array = stades.filter(func(s): return not order.has(s) and HIPPODROME_DIRS.has(s - last))
		if next.is_empty():
			return []
		order.append(next[0])
	return order if HIPPODROME_DIRS.has(order[0] - order[-1]) else []

static func _inside(p: Vector2, poly: Array) -> bool:  # even-odd
	var inside := false
	var j := poly.size() - 1
	for i in poly.size():
		var a: Vector2 = poly[i]
		var b: Vector2 = poly[j]
		if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x:
			inside = not inside
		j = i
	return inside

# [piece, turn] of the stade `id` in the city now.
func _hippodrome_pick(id: int) -> Array:
	if hippodrome_cache.has(id):
		return hippodrome_cache[id]
	var stades: Array = []
	var ids: Array = []
	for b in sim.get_buildings():  # id order (the core's)
		if b["type"] == "hippodrome":
			stades.append(Vector2i(b["x"], b["y"]))
			ids.append(int(b["id"]))
	var roads := {}
	for s in stades:
		for y in 4:
			for x in 4:
				if sim.get_tile(s.x + x, s.y + y)["road"]:
					roads[s + Vector2i(x, y)] = true
	var pieces := hippodrome_pieces(stades, roads)
	hippodrome_bridges.clear()
	for i in ids.size():
		hippodrome_cache[ids[i]] = pieces[stades[i]]
		if str(pieces[stades[i]][0]).begins_with("crosswalk"):
			for y in 4:
				for x in 4:
					if roads.has(stades[i] + Vector2i(x, y)):
						hippodrome_bridges[stades[i] + Vector2i(x, y)] = [stades[i], int(pieces[stades[i]][1])]
	return hippodrome_cache.get(id, ["straight", 0])

# The fisherman sails his boat (tools/blender/bo_fishery.py fishing_boat, docs/STYL-BUDOWLI.md ch. 25): her model
# instead of a walker's capsule, her bow along her heading; her sail unfurls strip by strip as her build rises from
# 0.9 to 1 over SAIL_UNFURL_S after she sets out, then fills and slackens in the wind (her work loop).
# The trireme (tools/blender/bo_wharf.py trireme_at_sea, docs/STYL-BUDOWLI.md ch. 48) comes whole, her sails set,
# rowing (her work loop); her middle lies at 1.5 tiles (the 3 x 3 wharf's plot), the fishing boat's at 1.
# The partner city's merchant ship (tools/blender/bo_pier.py trade_ship, docs/STYL-BUDOWLI.md ch. 53a) comes whole,
# her sail set and filling in the wind; her middle at 2 tiles (the 4 x 4 pier's plot).
const BOAT_WALKERS := {"fisherman": "fishery_boat", "trireme": "trireme", "frigate": "frigate", "trade_ship": "trade_ship"}
const BOAT_MIDDLE := {"fishery_boat": 1.0, "trireme": 1.5, "frigate": 1.5, "trade_ship": 2.0}
const WHOLE_BOATS := ["trireme", "frigate", "trade_ship"]
const SAIL_UNFURL_S := 2.5

# People with a body (tools/blender/bo_person.py, docs/STYL-POSTACI.md): the model faces +x as a boat does
# and turns to the heading; its walk is the model's work loop, held at the second that matches the distance walked
# (stride tiles a cycle of `cycle` seconds, both from the export), so the feet do not slide; the model's middle lies
# at 1 tile (the 2 x 2 plot it is built on). models/people.json (tools/blender/models.py) lists per walker role its
# people from the generator's cards (bo_people_gen.py: sex, age, standing, looks, story); a walker is the person its
# id picks, the same one every time.
const WALKER_MIDDLE := 1.0
static var people := {}  # walker role -> Array of {model, stride, cycle, card}
static var walker_stride := {}  # model -> tiles a cycle
static var walker_cycle := {}  # model -> seconds of the walk's frames in its loop
static var walker_idle := {}  # model -> [the loop's second where standing starts, its real seconds, its frames]
const WALKER_STILL := 0.3  # s without a step before a walker stands (STYL-POSTACI ch. 7 point 5)
static var walker_work := {}  # model -> [the loop's second where the work starts, its real seconds, its frames]
const PHASE_AT_TARGET := 5  # WalkerPhase::AtTarget (core walker.h): a miner at the rock, a lumberjack at the tree

static func load_people(dir: String) -> void:
	people = {}
	walker_stride = {}
	walker_cycle = {}
	walker_idle = {}
	walker_work = {}
	var f := FileAccess.open(dir + "people.json", FileAccess.READ)
	if f == null:
		return
	var parsed = JSON.parse_string(f.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		return
	people = parsed
	for role in people:
		for p in people[role]:
			walker_stride[p["model"]] = float(p["stride"])
			# the loop holds the walk's frames, then the idle's (bo_person.build): the walk plays inside its own
			var frames := int(p.get("frames", 0))
			walker_cycle[p["model"]] = frames / 24.0 if frames > 0 else float(p["cycle"])
			if float(p.get("idle", 0.0)) > 0.0:
				walker_idle[p["model"]] = [float(p["idle_at"]), float(p["idle"]), int(p["idle_frames"])]
			if float(p.get("work", 0.0)) > 0.0:  # the work at a target after the idle (bo_person WORK)
				walker_work[p["model"]] = [float(p["work_at"]), float(p["work"]), int(p["work_frames"])]

# The model of walker `id` of a role ("" if the role has no body yet).
static func person_model(type: String, id: int) -> String:
	var list: Array = people.get(type, [])
	return "" if list.is_empty() else String(list[posmod(id, list.size())]["model"])

# The second of a person's walk after `walked` tiles: one cycle per stride.
static func walk_second(model: String, walked: float) -> float:
	return fposmod(walked / walker_stride[model], 1.0) * walker_cycle[model]

# The second of a person's loop while standing `still` seconds: the idle part (its frames stored every 2/24 s,
# bo_person.IDLE_STEP, so it plays at half the loop's pace), each walker at its own point.
static func idle_second(model: String, still: float, id: int) -> float:
	var idle: Array = walker_idle[model]
	var part := fposmod(still / idle[1] + float(posmod(id * 7919, 1000)) / 1000.0, 1.0)
	return idle[0] + part * idle[2] / 24.0

# The second of the work part: the stroke at full speed, each walker at its own point of it.
static func work_second(model: String, still: float, id: int) -> float:
	var work: Array = walker_work[model]
	var part := fposmod(still / work[1] + float(posmod(id * 7919, 1000)) / 1000.0, 1.0)
	return work[0] + part * work[2] / 24.0

# The second of a person's loop: the walk by the distance, the work when it stands at its target (a miner at the
# rock) and has a work part, or the idle after WALKER_STILL seconds without a step.
static func person_second(model: String, walked: float, still: float, id: int, phase: int = 0) -> float:
	if still > WALKER_STILL and phase == PHASE_AT_TARGET and walker_work.has(model):
		return work_second(model, still - WALKER_STILL, id)
	if still > WALKER_STILL and walker_idle.has(model):
		return idle_second(model, still - WALKER_STILL, id)
	return walk_second(model, walked)

func _add_walker(id: int, type: String) -> void:
	if BOAT_WALKERS.has(type) and _model(BOAT_WALKERS[type]) != null:
		var boat := MeshInstance3D.new()
		boat.mesh = _model(BOAT_WALKERS[type])
		boat.material_override = _model_material(BOAT_WALKERS[type])
		var whole: bool = BOAT_WALKERS[type] in WHOLE_BOATS
		boat.set_instance_shader_parameter("build", 1.0 if whole else 0.9)
		boat.set_instance_shader_parameter("working", 1.0)
		boat.set_meta("boat", -1 if whole else Time.get_ticks_msec())
		boat.set_meta("middle", BOAT_MIDDLE[BOAT_WALKERS[type]])
		add_child(boat)
		walker_nodes[id] = boat
		return
	if people.is_empty():
		load_people(models_dir)
	var pm := person_model(type, id)
	if pm != "" and _model(pm) != null:
		var person := MeshInstance3D.new()
		person.mesh = _model(pm)
		person.material_override = _model_material(pm)
		person.set_instance_shader_parameter("build", 1.0)
		person.set_instance_shader_parameter("working", 1.0)
		person.set_meta("person", pm)
		person.set_meta("walked", 0.0)
		add_child(person)
		walker_nodes[id] = person
		return
	var node := MeshInstance3D.new()
	var capsule := CapsuleMesh.new()
	capsule.radius = 0.18
	capsule.height = 0.7
	var mat := StandardMaterial3D.new()
	mat.albedo_color = WALKER_COLORS.get(type, Color(0.9, 0.9, 0.9))
	capsule.material = mat
	node.mesh = capsule
	add_child(node)
	walker_nodes[id] = node

func _sync_walkers() -> void:
	# Interpolation between the current tile and the next one along the facing direction (presentation only).
	const STEP := [Vector2(0, -1), Vector2(1, 0), Vector2(0, 1), Vector2(-1, 0)]
	for w in sim.get_walkers():
		var node: MeshInstance3D = walker_nodes.get(w["id"])
		if node == null:
			_add_walker(w["id"], w["type"])  # after a load no spawn events come
			node = walker_nodes[w["id"]]
		# Entered the current tile at progress 0; approximate the next tile by the last direction.
		var p: Vector2 = Vector2(w["x"] + 0.5, w["y"] + 0.5) + STEP[w["dir"]] * clampf(w["progress"], 0.0, 1.0) * 0.5
		if w["type"] == "frigate" and node.has_meta("boat") and not node.has_meta("fire_checked"):
			node.set_meta("fire_checked", true)  # her fire is set when she is launched or comes home
			for hb in sim.get_buildings():
				if int(hb["id"]) == int(w.get("home", 0)):
					node.set_instance_shader_parameter("store", ship_fire_slots(hb.get("fruit_units", {})))
		if node.has_meta("boat"):  # her bow (the model's +x) to her heading: N, E, S, W; her middle at the point
			var basis := Basis(Vector3.UP, boat_heading(int(w["dir"])))
			var mid: float = node.get_meta("middle")
			node.transform = Transform3D(basis, Vector3(p.x, 0, p.y) - basis * Vector3(mid, 0, mid))
			if int(node.get_meta("boat")) >= 0:
				var since := (Time.get_ticks_msec() - int(node.get_meta("boat"))) / 1000.0
				node.set_instance_shader_parameter("build", sail_build(since))
			continue
		if node.has_meta("person"):  # facing its heading, its middle at the point, its walk by the distance
			var pb := Basis(Vector3.UP, boat_heading(int(w["dir"])))
			if int(w["phase"]) == PHASE_AT_TARGET and w.has("work_x"):  # facing the rock or tree it works
				pb = Basis(Vector3.UP, work_heading(Vector2(w["work_x"] - w["x"], w["work_y"] - w["y"])))
			var here := Vector3(p.x, crossing_height(p), p.y)
			var pm: String = node.get_meta("person")
			var now := Time.get_ticks_msec() / 1000.0
			if not node.has_meta("at") or (here - node.get_meta("at")).length() > 0.0001:
				if node.has_meta("at"):
					node.set_meta("walked", float(node.get_meta("walked")) + minf((here - node.get_meta("at")).length(), 1.0))
				node.set_meta("moved", now)
			node.set_meta("at", here)
			node.transform = Transform3D(pb, here - pb * Vector3(WALKER_MIDDLE, 0, WALKER_MIDDLE))
			node.set_instance_shader_parameter("loop_at", person_second(pm, node.get_meta("walked"),
				now - float(node.get_meta("moved")), int(w["id"]), int(w["phase"])))
			continue
		node.position = Vector3(p.x, 0.35 + crossing_height(p), p.y)

func _build_environment() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 35, 0)
	sun.shadow_enabled = true
	add_child(sun)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.62, 0.78, 0.92)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.75, 0.75, 0.8)
	env.environment = e
	add_child(env)
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 44
	add_child(cam)
	_add_outline()
	_place_camera()

# The ink outline (game/shaders/outline.gdshader): thin by default (owner, 2026-11-28), hidden in special views.
const OUTLINE_DEFAULT := 1
var outline: MeshInstance3D
var outline_level := OUTLINE_DEFAULT

func _add_outline() -> void:
	outline = MeshInstance3D.new()
	outline.name = "Outline"
	var quad := QuadMesh.new()
	quad.size = Vector2(2, 2)
	outline.mesh = quad
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/outline.gdshader")
	outline.material_override = mat
	outline.extra_cull_margin = 16384.0  # the quad is moved onto the screen in the shader: never cull it
	outline.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cam.add_child(outline)
	outline.position = Vector3(0, 0, -2)
	set_outline(OUTLINE_DEFAULT)

# 0 off, 1 thin, 2 strong.
func set_outline(level: int) -> void:
	outline_level = level
	(outline.material_override as ShaderMaterial).set_shader_parameter("width", float(level))
	outline.visible = level > 0 and overlay == ""

# The camera's depth range follows what it sees: an orthographic camera at the default far plane (4 000 m)
# spreads the sun's shadow map so thin that the shadows blur away (checked 2026-11-27: crisp at 120 m).
func _place_camera() -> void:
	cam.look_at_from_position(cam_target + Vector3(20, 22, 20), cam_target)
	cam.near = 1.0
	cam.far = 36.0 + 2.0 * cam.size + 20.0
	_apply_lod()
