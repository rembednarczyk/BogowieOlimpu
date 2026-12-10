# Deterministic screenshot harness (docs/PRAKTYKI.md ch. 8). Usage:
# xvfb-run -a godot --path game --rendering-driver vulkan --rendering-method mobile --resolution 1280x720 \
#   --script res://tests/screenshot.gd -- out=/abs/path.png frames=10 [speed=ticks_per_second]
extends SceneTree

var frames_left := 10
var out_path := "user://shot.png"
var speed := 0.0  # ticks per second of the demo; 0 keeps the scene default
var build_view := 0  # 1: a category column open, 2: houses dragged as a rectangle (E7), 3: the city report, 4: the army, 5: the world, 6: monuments layer by layer (P:26-28), 16: the demo's roadblocks, 17: agoras and stalls, 18: farms
var demo := ""  # demo=atlantis_gods and the like
var zoom := 0.0
var ruins := false  # build_view=17 ruins=1: the agoras, their stalls and two roadblocks fallen, at rest
var at := Vector2(-1, -1)
var view := ""  # view=water and the like: a special view (docs/gameplay/16)
var side := false  # side=1: build_view 9 from the side (heights)
var compare := ["res://models/", "res://models_b/"]  # compare=b,c: the two sets of build_view 9 (a = game/models)
var ruin_level := 3  # ruin_level=N: build_view 10 shows that level's fall
var ruin_story := ""  # ruin_story=potters: that look's own ruin (the shelters, level 1)
var outline := -1  # outline=0 off, 1 thin (the default), 2 strong (game/shaders/outline.gdshader)
var node: Node

func _init() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("out="):
			out_path = arg.substr(4)
		elif arg.begins_with("frames="):
			frames_left = int(arg.substr(7))
		elif arg.begins_with("speed="):
			speed = float(arg.substr(6))
		elif arg.begins_with("build_view="):
			build_view = int(arg.substr(11))
		elif arg.begins_with("demo="):
			demo = arg.substr(5)
		elif arg.begins_with("view="):
			view = arg.substr(5)
		elif arg == "ruins=1":
			ruins = true
		elif arg.begins_with("zoom="):  # the camera's size in tiles (closer: smaller)
			zoom = float(arg.substr(5))
		elif arg.begins_with("at="):  # the tile the camera looks at
			var xy := arg.substr(3).split(",")
			at = Vector2(float(xy[0]), float(xy[1]))
		elif arg.begins_with("compare="):
			compare = []
			for k in arg.substr(8).split(","):
				compare.append("res://models/" if k == "a" else "res://models_%s/" % k)
		elif arg == "side=1":
			side = true
		elif arg.begins_with("ruin_story="):
			ruin_story = arg.substr(11)
		elif arg.begins_with("ruin_level="):
			ruin_level = int(arg.substr(11))
		elif arg.begins_with("outline="):
			outline = int(arg.substr(8))
		elif arg.begins_with("dpi="):  # a phone's density: the interface in dp as there (ui_scale.gd)
			UiScale.forced_dpi = int(arg.substr(4))
	var scene: PackedScene = load("res://scenes/boot.tscn")
	node = scene.instantiate()
	node.set("use_save", false)  # never the player's save
	if demo != "":
		node.set("demo", demo)
	if speed > 0.0:
		node.set("ticks_per_second", speed)
	root.add_child(node)

# The showcases of models stand on the demo's far shore (tools/make_demo.py: rows 60-99 south of the strait, open
# meadow), off the city and off the water (owner, 2026-11-29): each view lays them out as before, in rows
# 28-57, and they are moved this far with the camera; `at=` is given in those same coordinates.
const SHOWCASES := [6, 7, 8, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89]
const SHOWCASE_SHIFT := Vector3(8, 0, 33)  # 8 tiles off the map's west edge

func _process(_delta: float) -> bool:
	if frames_left == 4 and outline >= 0:
		node.set_outline(outline)
	if frames_left == 4 and (zoom > 0.0 or at.x >= 0):
		if zoom > 0.0:
			node.cam.size = zoom
		if at.x >= 0:
			node.cam_target = Vector3(at.x, 0, at.y) + (SHOWCASE_SHIFT if build_view in SHOWCASES else Vector3.ZERO)
		node._place_camera()
	if view != "" and frames_left == 5:
		TranslationServer.set_locale("pl")
		node.set_overlay(view)
	if build_view > 0 and frames_left == 5:
		TranslationServer.set_locale("pl")
		var before := node.get_child_count()
		var cam_before: Vector3 = node.cam_target
		_build_view()
		if build_view in SHOWCASES:
			for i in range(before, node.get_child_count()):
				var c := node.get_child(i)
				if c is Node3D:
					(c as Node3D).position += SHOWCASE_SHIFT
			if node.cam_target != cam_before:
				node.cam_target += SHOWCASE_SHIFT
				node._place_camera()
	frames_left -= 1
	if frames_left == 0:
		var img := root.get_texture().get_image()
		img.save_png(out_path)
		print("SHOT ", out_path, " ", img.get_width(), "x", img.get_height(), " ", RenderingServer.get_video_adapter_name())
		quit()
	return false

func _build_view() -> void:
	if build_view == 3:
		node.ui.toggle_report()
	elif build_view == 4:
		if node.sim.get_companies().size() > 1:
			node.ui.army_world.assign_group([0, 1], 1)  # a group row above the companies (Z:137)
			node.ui.army_world.chosen = [0, 1]  # and a selection by rectangle
		node.ui.army_world.toggle_army()
	elif build_view == 5:
		node.ui.army_world.toggle_world()
	elif build_view == 6:  # four pyramids of 2 to 5 layers, each part built and whole (presentation only)
		var x := 4
		for p in [["pyramid_modest", 3, 2], ["pyramid_standard", 5, 3], ["pyramid_great", 7, 4], ["pyramid_majestic", 9, 5]]:
			for built in [p[2] / 2, p[2]]:
				node._add_building({"id": -x - built, "building_type": p[0], "x": x, "y": 46 - (0 if built == p[2] else p[1] + 1),
					"width": p[1], "height": p[1], "parent": 0, "levels": p[2], "built": built})
			x += p[1] + 1
		node.cam_target = Vector3(16, 0, 42)
		node.cam.size = 22.0
		node._place_camera()
	elif build_view == 7:  # a granary in each state of docs/ASSETY.md "Parametry budynku" (presentation only)
		var looks := [{"age_days": 0.6}, {"age_days": 1.6}, {"age_days": 3.2}, {"age_days": 40},
			{"age_days": 1920}, {"age_days": 40, "damage_risk": 500}, {"age_days": 40, "damage_risk": 700},
			{"age_days": 40, "damage_risk": 900}, {"age_days": 40, "burning_days": 25}, {"age_days": 40, "burning_days": 5}]
		for i in looks.size():
			var mi := MeshInstance3D.new()
			mi.mesh = node._model("granary")
			mi.material_override = node._building_material()
			mi.position = Vector3(2 + (i % 5) * 5, 0.2, 40 + (i / 5) * 6)
			node.add_child(mi)
			node._set_look(mi, looks[i])
		for k in 2:  # an observatory working (its armillary sphere turns) and one idle
			var obs := MeshInstance3D.new()
			obs.mesh = node._model("observatory")
			obs.material_override = node._building_material()
			obs.position = Vector3(30 + 6 * k, 0.2, 40)
			node.add_child(obs)
			node._set_look(obs, {"age_days": 40, "workers": 1 - k})
		if zoom == 0.0:
			node.cam_target = Vector3(14, 0, 45)
			node.cam.size = 26.0
			node._place_camera()
	elif build_view == 8:  # the seven levels of the house, close up; then a city house going up and falling apart
		node.lod_close = true
		var rows := []
		for level in 7:
			rows.append(["common_housing_%d" % (level + 1), {"age_days": 40}, Vector2(2 + level * 2.6, 40)])
		var phases := [0.15, 0.3, 0.45, 0.6, 0.75, 0.9]
		for i in phases.size():
			rows.append(["common_housing_7", {"age_days": phases[i] * 4.0}, Vector2(2 + i * 2.6, 44)])
		rows.append(["common_housing_7", {"age_days": 1920, "damage_risk": 900}, Vector2(2 + 6 * 2.6, 44)])
		for r in rows:
			var mi := MeshInstance3D.new()
			mi.mesh = node._model(r[0])
			mi.material_override = node._building_material()
			mi.position = Vector3(r[2].x, 0.2, r[2].y)
			node.add_child(mi)
			node._set_look(mi, r[1])
		if zoom == 0.0:
			node.cam_target = Vector3(10, 0, 42.5)
			node.cam.size = 16.0
			node._place_camera()
		node.lod_close = true
	elif build_view == 11:  # granaries with food in their 8 bins (boot.gd store_slots): empty, a little, mixed, full
		node.ui.visible = false
		var fills := [{"wheat": 3}, {"wheat": 6, "carrots": 3, "cheese": 4, "fish": 8, "onions": 2}, {"oranges": 9, "meat": 4},
			{"wheat": 4, "carrots": 4, "onions": 4, "cheese": 4, "fish": 4, "urchins": 4, "pork": 4, "meat": 4},
			{"oranges": 5, "meat": 7, "pork": 1, "urchins": 12}, {"wheat": 6, "carrots": 3, "cheese": 4, "fish": 8, "onions": 2}]
		for i in fills.size():
			var mi := MeshInstance3D.new()
			mi.mesh = node._model(["granary", "granary_timber", "granary_stone", "granary_crane", "granary", "granary_lod1"][i])
			mi.material_override = node._building_material()
			mi.position = Vector3(2 + (i % 3) * 5, 0.2, 40 + (i / 3) * 5)
			node.add_child(mi)
			node._set_look(mi, {"age_days": 40})
			mi.set_instance_shader_parameter("store", node.store_slots(fills[i]))
		if zoom == 0.0:
			node.cam_target = Vector3(9, 0, 44.5)
			node.cam.size = 14.0
			node._place_camera()
	elif build_view == 13:  # every far view (LOD1) in a grid: levels 1-7 in rows of their stories, the granaries;
		# back=1 turns each half round, to see its other sides
		node.ui.visible = false
		var back := OS.get_cmdline_user_args().has("back=1")
		var names := []
		for arg in OS.get_cmdline_user_args():
			if arg.begins_with("pair="):  # pair=common_housing_4: its close and far view side by side
				var n := arg.substr(5)
				names = [n, n + "_lod1", n, n + "_lod1"]
		if names.is_empty():
			for level in range(1, 8):
				for story in ["", "_shepherds", "_potters", "_gardeners"]:
					names.append("common_housing_%d%s_lod1" % [level, story])
			names += ["granary_lod1", "granary_timber_lod1", "granary_stone_lod1", "granary_crane_lod1"]
		for i in names.size():
			var mi := MeshInstance3D.new()
			mi.mesh = node._model(names[i])
			mi.material_override = node._building_material()
			var big: bool = names[i].begins_with("granary")
			var col: int = i % 4
			var row: int = i / 4
			var pos := Vector3(2 + col * (5.5 if big else 3.0) + (0.0 if not big else 0.0), 0.2, 30 + row * 3.0 + (1.0 if big else 0.0))
			var size := 4.0 if big else 2.0
			mi.transform = Transform3D(Basis(Vector3.UP, PI) if back else Basis(), pos + (Vector3(size, 0, size) if back else Vector3.ZERO))
			node.add_child(mi)
			node._set_look(mi, {"age_days": 40})
			if big:
				mi.set_instance_shader_parameter("store", node.store_slots({"wheat": 6, "cheese": 4, "fish": 5}))
		if zoom == 0.0:
			node.cam_target = Vector3(8, 0, 42)
			node.cam.size = 18.0
			node._place_camera()
	elif build_view == 15:  # storehouses (bo_goods.py): the plain one empty, a little, mixed, full; the three
		# stories mixed; the far view mixed
		node.ui.visible = false
		var fills := [{}, {"wood": 3, "olive_oil": 2}, {"olives": 4, "fleece": 6, "olive_oil": 4, "marble": 3, "wood": 8, "sculpture": 2},
			{"grapes": 4, "fleece": 4, "wine": 4, "marble": 4, "bronze": 4, "sculpture": 1, "armor": 4, "orichalc": 4}]
		var mixed: Dictionary = fills[2]
		var rows := [["storehouse", fills[0]], ["storehouse", fills[1]], ["storehouse", mixed], ["storehouse", fills[3]],
			["storehouse_timber", mixed], ["storehouse_stone", mixed], ["storehouse_crane", mixed], ["storehouse_lod1", mixed]]
		for i in rows.size():
			var mi := MeshInstance3D.new()
			mi.mesh = node._model(rows[i][0])
			mi.material_override = node._model_material(rows[i][0])
			mi.position = Vector3(2 + (i % 4) * 4.0, 0.2, 30 + (i / 4) * 4.0)
			node.add_child(mi)
			node._set_look(mi, {"age_days": 40, "workers": 1})
			mi.set_instance_shader_parameter("store", node.store_slots(rows[i][1], node.STOREHOUSE_ORDER))
		if zoom == 0.0:
			node.cam_target = Vector3(9, 0, 34)
			node.cam.size = 14.0
			node._place_camera()
	elif build_view == 18:  # farms (tools/blender/bo_farm.py, docs/STYL-BUDOWLI.md ch. 19): a row a crop (wheat,
		# carrots, onions), stages 0 to 5 at full staff, then the ripe crop half staffed and with no staff
		node.ui.visible = false
		var crops := ["wheat_farm", "carrot_farm", "onion_farm"]
		var stories := ["old", "young", "wealthy"]
		for row in crops.size():
			for col in 8:
				var mi := MeshInstance3D.new()
				var name: String = crops[row] + "_" + stories[(row + col) % 3]
				mi.mesh = node._model(name)
				mi.material_override = node._building_material()
				mi.position = Vector3(1 + col * 3.4, 0, 47 + row * 3.4)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40})
				var growth := minf(col / 5.0, 1.0)
				var staffing := 100 if col < 6 else (50 if col == 6 else 0)
				mi.set_instance_shader_parameter("store", node.farm_slots(growth, staffing))
		if zoom == 0.0:
			node.cam_target = Vector3(14, 0, 52)
			node.cam.size = 16.0
			node._place_camera()
	elif build_view == 17:  # agoras and stalls (tools/blender/bo_market.py, docs/STYL-BUDOWLI.md ch. 18): a grand
		# agora with the six kinds of stall, a common one with the three stories of the oil stall, one with the chariot stall;
		# every good shown
		node.ui.visible = false
		var sets := [["grand_agora", Vector2(2, 28), [["food_vendor_stall_family", 0, 0], ["fleece_vendor_stall_foreign", 0, 2],
			["oil_vendor_stall_festive", 0, 4], ["wine_vendor_stall_family", 3, 0], ["arms_vendor_stall_foreign", 3, 2],
			["horse_trainer_stall_festive", 3, 4]]],
			["common_agora", Vector2(9, 28), [["oil_vendor_stall_family", 0, 0], ["oil_vendor_stall_foreign", 0, 2],
			["oil_vendor_stall_festive", 0, 4]]], ["common_agora", Vector2(14, 28), [["chariot_vendor_stall_family", 0, 0]]]]
		var sfx := "_ruin" if ruins else ""
		for set in sets:
			var base := MeshInstance3D.new()
			base.mesh = node._model(set[0] + sfx)
			base.material_override = node._ruin_material(set[0] + sfx) if ruins else node._building_material()
			base.position = Vector3(set[1].x, 0, set[1].y)
			node.add_child(base)
			node._set_look(base, {"age_days": 40})
			for st in set[2]:
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(st[0] + sfx)
				mi.material_override = node._ruin_material(st[0] + sfx) if ruins else node._building_material()
				var basis := Basis(Vector3.UP, PI / 2.0)  # front east, toward the road lane (and the camera)
				mi.transform = Transform3D(basis, Vector3(set[1].x + st[1] + 1, 0, set[1].y + st[2] + 1) - basis * Vector3(1, 0, 1))
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 4})
				mi.set_instance_shader_parameter("goods", 65535.0)
		for i in (2 if ruins else 0):  # the roadblocks' ruins (an earthquake took them, boot.gd _fall_roadblock)
			var rb := MeshInstance3D.new()
			var rname: String = ["roadblock_beam_ruin", "roadblock_trestle_ruin"][i]
			rb.mesh = node._model(rname)
			rb.material_override = node._ruin_material(rname)
			rb.position = Vector3(17 + i * 1.5, 0, 29)
			node.add_child(rb)
			rb.set_instance_shader_parameter("damage", 2.0)
		if zoom == 0.0:
			node.cam_target = Vector3(9.5, 0, 31)
			node.cam.size = 14.0
			node._place_camera()
	elif build_view == 16:  # the demo's roadblocks (docs/STYL-BUDOWLI.md ch. 17): at the foot of the hill's two
		# roads (north-south, turned) and on the main road at x 76 (west-east)
		node.ui.visible = false
		if zoom == 0.0:
			node.cam_target = Vector3(84, 0, 10.5)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 14:  # fountains (tools/blender/bo_fountain.py): working (full, its water running), idle
		# (dry), and the far view working; plain, bowls, dolphin, amphora
		node.ui.visible = false
		var kinds := ["fountain", "fountain_bowls", "fountain_dolphin", "fountain_amphora"]
		for row in 3:
			for i in kinds.size():
				var name: String = kinds[i] + ("_lod1" if row == 2 else "")
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._building_material()
				mi.position = Vector3(2 + i * 3.0, 0.2, 30 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 0 if row == 1 else 4})
		if zoom == 0.0:
			node.cam_target = Vector3(7, 0, 34)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 20:  # works offices (tools/blender/bo_works.py, docs/STYL-BUDOWLI.md ch. 21): the three stories
		# at work, their grindstone at 0, 1 and 2 s of its loop; their far views; their ruins at rest
		node.ui.visible = false
		var stories := ["fire", "builders", "tools"]
		for i in stories.size():
			for row in 3:
				var name: String = "maintenance_office_" + stories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"maintenance_office_" + stories[i])
				mi.position = Vector3(1 + i * 2.6, 0, 40 + row * 2.6)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 5})
				if row == 0:
					mi.set_instance_shader_parameter("loop_at", float(i))
		if zoom == 0.0:
			node.cam_target = Vector3(4.5, 0, 43.5)
			node.cam.size = 9.0
			node._place_camera()
	elif build_view == 46:  # trireme wharves (tools/blender/bo_wharf.py, docs/STYL-BUDOWLI.md ch. 48): the three
		# stories with her keel, her ribs and her planking, then finished, then launched (timber and armour coming in);
		# a far view, a ruin (on the showcase's meadow: the water side over grass)
		node.ui.visible = false
		var wstories := ["anchors", "altar", "sail"]
		var states := [[{"wood": 4, "armor": 4}, 0, 0.1], [{"wood": 4, "armor": 4}, 0, 0.3], [{"wood": 4, "armor": 3}, 0, 0.6]]
		for i in wstories.size():
			var name: String = "trireme_wharf_" + wstories[i]
			var mi := MeshInstance3D.new()
			mi.mesh = node._model(name)
			mi.material_override = node._model_material(name)
			mi.position = Vector3(1 + i * 4.0, 0, 41)
			node.add_child(mi)
			node._set_look(mi, {"age_days": 40, "workers": 100})
			mi.set_instance_shader_parameter("loop_at", [0.5, 2.0, 3.5][i])
			mi.set_instance_shader_parameter("store", node.wharf_slots(states[i][0], states[i][1], states[i][2]))
		for k in 4:  # finished, launched, the far view finished, the ruin
			var name2: String = "trireme_wharf_anchors" + ["", "", "_lod1", "_ruin"][k]
			var m2 := MeshInstance3D.new()
			m2.mesh = node._model(name2)
			m2.material_override = node._ruin_material(name2) if k == 3 else node._model_material("trireme_wharf_anchors")
			m2.position = Vector3(1 + k * 4.0, 0, 45.5)
			node.add_child(m2)
			node._set_look(m2, {"age_days": 40, "workers": 100})
			if k < 3:
				m2.set_instance_shader_parameter("store", node.wharf_slots({"wood": 4 if k == 1 else 4, "armor": 4 if k != 1 else 1},
					1 if k == 1 else 0, 0.0 if k == 1 else 0.9))
		# a patch of sea for her, over the showcase's meadow (the water tiles' colour); she and it raised by the
		# water's depth under the ground (0.15), so her waterline lies on it as on a water tile
		var pool := MeshInstance3D.new()
		var pool_box := BoxMesh.new()
		pool_box.size = Vector3(13.0, 0.1, 3.6)
		var pool_mat := StandardMaterial3D.new()
		pool_mat.albedo_color = node.TERRAIN_COLORS["water"]
		pool_box.material = pool_mat
		pool.mesh = pool_box
		pool.position = Vector3(1 + 6.5, -0.04, 51.5)
		node.add_child(pool)
		for k in 2:  # the trireme on the water (the `trireme` walker), rowing; her far view
			var sea := MeshInstance3D.new()
			sea.mesh = node._model("trireme" + ["", "_lod1"][k])
			sea.material_override = node._model_material("trireme")
			sea.position = Vector3(1 + k * 6.0, 0.15, 50)
			node.add_child(sea)
			sea.set_instance_shader_parameter("build", 1.0)
			sea.set_instance_shader_parameter("working", 1.0)
		if zoom == 0.0:
			node.cam_target = Vector3(8.0, 0, 45.0)
			node.cam.size = 18.0
			node._place_camera()
	elif build_view == 50 or build_view == 51:  # water crossings (tools/blender/bo_crossing.py, docs/STYL-BUDOWLI.md
		# ch. 51): 1, 2 and 3 tiles (small, timber), 4, 6 and 8 (large, stone arches); 51: the Atlantean bridges (ch. 52)
		# of the same lengths; over a patch of water from a bank in the north, each landing on a tongue of land; their
		# far views in a second row. All raised by the water's depth (0.15), as view 46.
		node.ui.visible = false
		var kind := "water_crossing" if build_view == 50 else "bridge"
		var spans := [1, 2, 3, 4, 6, 8]
		for row in 2:
			var z0 := 40.0 + row * 9.5
			var pool := MeshInstance3D.new()
			var pool_box := BoxMesh.new()
			pool_box.size = Vector3(9.5, 0.1, 8.0)
			var pool_mat := StandardMaterial3D.new()
			pool_mat.albedo_color = node.TERRAIN_COLORS["water"]
			pool_box.material = pool_mat
			pool.mesh = pool_box
			pool.position = Vector3(4.75, -0.04, z0 + 4.0)
			node.add_child(pool)
			var grass_mat := StandardMaterial3D.new()
			grass_mat.albedo_color = Color(0.68, 0.78, 0.42)  # as the lit ground reads
			var banks := [[4.75, 9.5, z0 - 0.6, 1.2]]  # x centre, width, z centre, depth
			for i in spans.size():
				var x := 0.5 + i * 1.5
				banks.append([x + 0.5, 1.1, z0 + spans[i] + (8.0 - spans[i]) / 2.0 + 0.1, 8.0 - spans[i] + 0.2])
				var cname: String = "%s_%d%s" % [kind, spans[i], ["", "_lod1"][row]]
				var cm := MeshInstance3D.new()
				cm.mesh = node._model(cname)
				cm.material_override = node._model_material("%s_%d" % [kind, spans[i]])
				cm.position = Vector3(x, 0.15, z0)
				node.add_child(cm)
				node._set_look(cm, {"age_days": 40, "type": kind})
			for bk in banks:
				if bk[3] <= 0.25:
					continue
				var bank := MeshInstance3D.new()
				var bank_box := BoxMesh.new()
				bank_box.size = Vector3(bk[1], 0.2, bk[3])
				bank_box.material = grass_mat
				bank.mesh = bank_box
				bank.position = Vector3(bk[0], 0.05, bk[2])
				node.add_child(bank)
		if zoom == 0.0:
			node.cam_target = Vector3(5.0, 0, 48.0)
			node.cam.size = 17.0
			node._place_camera()
	elif build_view == 52:  # trade piers (tools/blender/bo_pier.py, docs/STYL-BUDOWLI.md ch. 53): the three stories
		# at work (the crane) with goods in their bays, then their far views and ruins; a strip of sea under each mole
		node.ui.visible = false
		var pstories := ["hermes", "amphorae", "measures"]
		var fills := [{"wheat": 4, "fish": 3, "olive_oil": 4, "wine": 4, "wood": 6, "sculpture": 1},
			{"carrots": 4, "onions": 2, "fleece": 4, "marble": 4, "bronze": 3}, {"cheese": 4, "oranges": 4, "grapes": 4, "armor": 4, "orichalc": 2}]
		for row in 3:
			var pool := MeshInstance3D.new()
			var pool_box := BoxMesh.new()
			pool_box.size = Vector3(19.0, 0.1, 2.2)
			var pool_mat := StandardMaterial3D.new()
			pool_mat.albedo_color = node.TERRAIN_COLORS["water"]
			pool_box.material = pool_mat
			pool.mesh = pool_box
			pool.position = Vector3(1 + 9.5, -0.2, 40 + row * 6.5 - 1.1)
			node.add_child(pool)
			if row < 2:  # the merchant ship (ch. 53a) on the sea east of them, her middle on the strip, sailing
				var ship := MeshInstance3D.new()
				ship.mesh = node._model("trade_ship" + ["", "_lod1"][row])
				ship.material_override = node._model_material("trade_ship")
				ship.position = Vector3(15.5, 0, 40 + row * 6.5 - 1.1 - 2.0)
				ship.set_instance_shader_parameter("build", 1.0)
				ship.set_instance_shader_parameter("working", 1.0)
				node.add_child(ship)
			for i in pstories.size():
				var pname: String = "pier_" + pstories[i] + ["", "_lod1", "_ruin"][row]
				var pm := MeshInstance3D.new()
				pm.mesh = node._model(pname)
				pm.material_override = node._ruin_material(pname) if row == 2 else node._model_material("pier_" + pstories[i])
				pm.position = Vector3(1 + i * 5.0, 0, 40 + row * 6.5)
				node.add_child(pm)
				node._set_look(pm, {"age_days": 40, "type": "pier", "workers": 24})
				pm.set_instance_shader_parameter("loop_at", [2.0, 5.5, 7.5][i])
				if row < 2:
					pm.set_instance_shader_parameter("store", node.store_slots(fills[i], node.PIER_ORDER))
		if zoom == 0.0:
			node.cam_target = Vector3(10.0, 0, 48.0)
			node.cam.size = 24.0
			node._place_camera()
	elif build_view == 53:  # trading posts (tools/blender/bo_trading.py, docs/STYL-BUDOWLI.md ch. 54): the three
		# stories at work (the steelyard weighing) with goods in their bays, then their far views and ruins
		node.ui.visible = false
		var tpstories := ["horse", "rugs", "kerykeion"]
		var tfills := [{"wheat": 4, "fleece": 4, "olive_oil": 4, "wine": 4, "marble": 6, "sculpture": 1},
			{"onions": 4, "cheese": 2, "grapes": 4, "bronze": 4, "armor": 3}, {"carrots": 4, "olives": 4, "wood": 8, "orichalc": 2}]
		for row in 3:
			for i in tpstories.size():
				var tpname: String = "trading_post_" + tpstories[i] + ["", "_lod1", "_ruin"][row]
				var tpm := MeshInstance3D.new()
				tpm.mesh = node._model(tpname)
				tpm.material_override = node._ruin_material(tpname) if row == 2 else node._model_material("trading_post_" + tpstories[i])
				tpm.position = Vector3(1 + i * 5.0, 0, 40 + row * 5.0)
				node.add_child(tpm)
				node._set_look(tpm, {"age_days": 40, "type": "trading_post", "workers": 24})
				tpm.set_instance_shader_parameter("loop_at", [2.0, 4.5, 7.0][i])
				if row < 2:
					tpm.set_instance_shader_parameter("store", node.store_slots(tfills[i], node.PIER_ORDER))
		if zoom == 0.0:
			node.cam_target = Vector3(8.0, 0, 47.0)
			node.cam.size = 19.0
			node._place_camera()
	elif build_view == 54:  # colleges (tools/blender/bo_college.py, docs/STYL-BUDOWLI.md ch. 55): the three stories at
		# work (the compass turning), their far views and ruins
		node.ui.visible = false
		var cstories := ["athena", "scrolls", "klepsydra"]
		for i in cstories.size():
			for row in 3:
				var cname: String = "college_" + cstories[i] + ["", "_lod1", "_ruin"][row]
				var cm := MeshInstance3D.new()
				cm.mesh = node._model(cname)
				cm.material_override = node._ruin_material(cname) if row == 2 else node._model_material("college_" + cstories[i])
				cm.position = Vector3(1 + i * 4.0, 0, 40 + row * 4.0)
				node.add_child(cm)
				node._set_look(cm, {"age_days": 40, "type": "college", "workers": 12})
				cm.set_instance_shader_parameter("loop_at", [0.5, 2.5, 5.0][i])
		if zoom == 0.0:
			node.cam_target = Vector3(7.0, 0, 46.0)
			node.cam.size = 14.0
			node._place_camera()
	elif build_view == 65:  # the hippodrome (tools/blender/bo_hippodrome.py, docs/STYL-BUDOWLI.md ch. 66): a loop of 8 stades
		# with a crosswalk on its north side, each piece and its turn as the game picks them (boot.gd hippodrome_pieces);
		# the same loop in the far view beside it
		node.ui.visible = false
		var ring := [Vector2i(0, 0), Vector2i(4, 0), Vector2i(8, 0), Vector2i(8, 4), Vector2i(8, 8), Vector2i(4, 8),
			Vector2i(0, 8), Vector2i(0, 4)]
		var roads := {}
		for k in 4:
			roads[Vector2i(5, k)] = true
		var pieces: Dictionary = node.hippodrome_pieces(ring, roads)
		for far in 2:
			for at in ring:
				var hname: String = "hippodrome_" + str(pieces[at][0])
				var hm := MeshInstance3D.new()
				hm.mesh = node._model(hname + ("_lod1" if far else ""))
				hm.material_override = node._model_material(hname)
				var basis := Basis(Vector3.UP, int(pieces[at][1]) * PI / 2.0)
				var centre := Vector3(1 + far * 14 + at.x + 2.0, 0, 30 + at.y + 2.0)
				hm.transform = Transform3D(basis, centre - basis * Vector3(2, 0, 2))
				node.add_child(hm)
				node._set_look(hm, {"age_days": 40, "type": "hippodrome"})
		if zoom == 0.0:
			node.cam_target = Vector3(7.0, 0, 34.0)
			node.cam.size = 18.0
			node._place_camera()
	elif build_view == 66:  # elite houses (tools/blender/bo_elite.py, docs/STYL-BUDOWLI.md ch. 67): the vacant plot and the
		# four levels (stories athlete, merchant, priest, athlete) with all their goods, their far views, the ruins
		node.ui.visible = false
		var enames := ["elite_housing_0", "elite_housing_1_athlete", "elite_housing_2_merchant", "elite_housing_3_priest",
			"elite_housing_4_athlete"]
		for i in enames.size():
			for row in 3:
				if row == 2 and i == 0:
					continue  # the vacant plot has no ruin
				var ename: String = enames[i] + ["", "_lod1", "_ruin"][row]
				var em := MeshInstance3D.new()
				em.mesh = node._model(ename)
				em.material_override = node._ruin_material(ename) if row == 2 else node._model_material(enames[i])
				em.position = Vector3(1 + i * 5.0, 0, 33 + row * 5.0)
				node.add_child(em)
				node._set_look(em, {"age_days": 40, "type": "elite_housing", "house_goods": [1, 1, 1, 1, 1, 1]})
		if zoom == 0.0:
			node.cam_target = Vector3(13.0, 0, 40.0)
			node.cam.size = 22.0
			node._place_camera()
	elif build_view == 68:  # walls, towers, gates (tools/blender/bo_walls.py, docs/STYL-BUDOWLI.md ch. 69): an enclosure of
		# wall with a gate on its north side, a tower at each northern corner, a stretch two thick in the south; each
		# wall's piece, turn and story as the game picks them (boot.gd wall_pick, fort_model); below, Atlantis's towers and gate
		node.ui.visible = false
		var forts := {}  # tile -> [type, id, size]
		var fid := [1]  # a lambda captures by value: the count in an array
		var lay := func(type: String, at: Vector2i, size: Vector2i) -> void:
			forts[at] = [type, fid[0], size]
			fid[0] += 1
		lay.call("gatehouse", Vector2i(6, 0), Vector2i(5, 3))
		lay.call("tower", Vector2i(0, 1), Vector2i(2, 2))
		lay.call("tower", Vector2i(15, 1), Vector2i(2, 2))
		for x in [2, 3, 4, 5, 11, 12, 13, 14]:
			lay.call("wall", Vector2i(x, 1), Vector2i.ONE)
		for y in range(3, 9):
			lay.call("wall", Vector2i(0, y), Vector2i.ONE)
			lay.call("wall", Vector2i(16, y), Vector2i.ONE)
		for x in range(1, 16):
			lay.call("wall", Vector2i(x, 8), Vector2i.ONE)
		for x in range(5, 10):
			lay.call("wall", Vector2i(x, 7), Vector2i.ONE)
		node.fort_tiles.clear()
		for at in forts:
			for dy in forts[at][2].y:
				for dx in forts[at][2].x:
					node.fort_tiles[at + Vector2i(dx, dy)] = forts[at][1]
		var place := func(mname: String, look: String, at: Vector2i, size: Vector2i, turn: int) -> void:
			var fm := MeshInstance3D.new()
			fm.mesh = node._model(mname)
			fm.material_override = node._model_material(look)
			var mw := size.x if turn % 2 == 0 else size.y
			var mh := size.y if turn % 2 == 0 else size.x
			var basis := Basis(Vector3.UP, turn * PI / 2.0)
			var centre := Vector3(1 + at.x + size.x / 2.0, 0, 29 + at.y + size.y / 2.0)
			fm.transform = Transform3D(basis, centre - basis * Vector3(mw / 2.0, 0, mh / 2.0))
			node.add_child(fm)
			node._set_look(fm, {"age_days": 40, "type": look.split("_")[0]})
		for at in forts:
			var type: String = forts[at][0]
			var pick: Array = node.wall_pick(node._wall_near(at)) if type == "wall" else ["", 0]
			var mname: String = node.fort_model(type, forts[at][1], pick[0], false)
			place.call(mname, mname, at, forts[at][2], int(pick[1]))
		for i in 3:
			var tname: String = "tower_atlantean_" + ["new", "patched", "ivy"][i]
			place.call(tname, tname, Vector2i(1 + i * 4, 11), Vector2i(2, 2), 0)
			place.call(tname + "_lod1", tname, Vector2i(1 + i * 4, 14), Vector2i(2, 2), 0)
		place.call("gatehouse_atlantean_patched", "gatehouse_atlantean_patched", Vector2i(13, 11), Vector2i(5, 3), 0)
		place.call("gatehouse_atlantean_patched_lod1", "gatehouse_atlantean_patched", Vector2i(13, 15), Vector2i(5, 3), 0)
		if zoom == 0.0:
			node.cam_target = Vector3(9.5, 0, 37.0)
			node.cam.size = 22.0
			node._place_camera()
	elif build_view == 69:  # Greek decorations (tools/blender/bo_aesthetics.py, docs/STYL-BUDOWLI.md ch. 70): a row per
		# building, its three stories and the first one's far view; the pond's water moving
		node.ui.visible = false
		var drows := [["column", 1, ["doric", "ionic", "corinthian"]], ["park", 1, ["olive", "cypress", "oleander"]],
			["bench", 1, ["laurel", "cypress", "pots"]], ["flower_garden", 2, ["urn", "cypress", "well"]],
			["gazebo", 2, ["vine", "roses", "ivy"]], ["hedge_maze", 3, ["herm", "cypress", "urn"]],
			["fish_pond", 4, ["lilies", "bridge", "island"]]]
		var dz := 29.0
		for r in drows:
			var size: int = r[1]
			for i in 4:
				var story: String = r[2][min(i, 2)]
				var dname: String = r[0] + "_" + story + ("_lod1" if i == 3 else "")
				var dm := MeshInstance3D.new()
				dm.mesh = node._model(dname)
				dm.material_override = node._model_material(r[0] + "_" + story)
				dm.position = Vector3(1 + i * (size + 1.0), 0, dz)
				node.add_child(dm)
				node._set_look(dm, {"age_days": 40, "type": r[0], "workers": 0})
			dz += size + 1.0
		if zoom == 0.0:
			node.cam_target = Vector3(9.0, 0, 40.0)
			node.cam.size = 19.0
			node._place_camera()
	elif build_view == 70:  # boulevards, avenues, commemorative monuments (tools/blender/bo_aesthetics.py, docs/STYL-BUDOWLI.md
		# ch. 71-72): a boulevard along a north-south road, an avenue along an east-west road (its pieces and turns as
		# boot.gd ornament_piece picks them; the road a flat strip), the monument's three stories and their far views
		node.ui.visible = false
		var road_mat := StandardMaterial3D.new()
		road_mat.albedo_color = Color(0.72, 0.66, 0.55)
		var strip := func(at: Vector2i, size: Vector2i) -> void:
			var rm := MeshInstance3D.new()
			var box := BoxMesh.new()
			box.size = Vector3(size.x, 0.02, size.y)
			box.material = road_mat
			rm.mesh = box
			rm.position = Vector3(at.x + size.x / 2.0, 0.01, at.y + size.y / 2.0)
			node.add_child(rm)
		var piece := func(type: String, at: Vector2i, road: Vector2i) -> void:
			var op: Array = node.ornament_piece(type, at, road)
			var pm := MeshInstance3D.new()
			pm.mesh = node._model(op[0])
			pm.material_override = node._model_material(op[0])
			var pb := Basis(Vector3.UP, int(op[1]) * PI / 2.0)
			pm.transform = Transform3D(pb, Vector3(at.x + 0.5, 0, at.y + 0.5) - pb * Vector3(0.5, 0, 0.5))
			node.add_child(pm)
			node._set_look(pm, {"age_days": 40, "type": type})
		strip.call(Vector2i(3, 29), Vector2i(1, 8))
		for y in range(29, 37):
			piece.call("boulevard", Vector2i(2, y), Vector2i(3, y))
			piece.call("boulevard", Vector2i(4, y), Vector2i(3, y))
		strip.call(Vector2i(6, 31), Vector2i(8, 1))
		for x in range(6, 14):
			piece.call("avenue", Vector2i(x, 30), Vector2i(x, 31))
		for i in 3:
			var story: String = ["statue", "column", "trophy"][i]
			for row in 2:
				var mm := MeshInstance3D.new()
				mm.mesh = node._model("commemorative_monument_" + story + ["", "_lod1"][row])
				mm.material_override = node._model_material("commemorative_monument_" + story)
				mm.position = Vector3(6 + i * 4, 0, 33 + row * 4)
				node.add_child(mm)
				node._set_look(mm, {"age_days": 40, "type": "commemorative_monument"})
		if zoom == 0.0:
			node.cam_target = Vector3(9.0, 0, 35.0)
			node.cam.size = 15.0
			node._place_camera()
	elif build_view == 73:  # columns joined by arches (docs/STYL-BUDOWLI.md ch. 76): a colonnade east-west of all three orders,
		# a row north-south off it, a lone column; the arches as boot.gd arch_pairs and arch_transform set them; behind,
		# the same in the far view
		node.ui.visible = false
		var cols := {}
		for x in range(0, 6):
			cols[Vector2i(x, 33)] = ["doric", "ionic", "corinthian"][x % 3]
		for y in range(34, 37):
			cols[Vector2i(2, y)] = ["ionic", "corinthian", "doric"][y % 3]
		cols[Vector2i(5, 36)] = "corinthian"
		for far in 2:
			var off := Vector2i(8, -4) if far == 1 else Vector2i.ZERO
			var sfx: String = "_lod1" if far == 1 else ""
			var shifted := {}
			for at in cols:
				shifted[at + off] = cols[at]
				var cm := MeshInstance3D.new()
				cm.mesh = node._model("column_" + cols[at] + sfx)
				cm.material_override = node._model_material("column_" + cols[at])
				cm.position = Vector3((at + off).x, 0, (at + off).y)
				node.add_child(cm)
				node._set_look(cm, {"age_days": 40, "type": "column"})
			for p in node.arch_pairs(shifted):
				var am := MeshInstance3D.new()
				am.mesh = node._model(node.ARCH_MODEL + sfx)
				am.material_override = node._model_material(node.ARCH_MODEL)
				am.transform = node.arch_transform(p[0], p[1])
				node.add_child(am)
				node._set_look(am, {"age_days": 40, "type": "column"})
		if zoom == 0.0:
			node.cam_target = Vector3(6.0, 0, 33.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view in [75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89]:  # a sanctuary (docs/STYL-BUDOWLI.md ch. 78; 75 the Grove of Dionysus, 76 Hermes' Refuge,
		# 77 Aphrodite's sanctuary, 78 the sanctuary of Ares, 79 of Hephaestus, 80 of Artemis, 81 of Apollo, 82 of Athena, 83 of Atlas, 84 of Demeter, 85 of Hera, 86 of Hades, 87 of Poseidon, 88 of Zeus, 89 the Citadel of Poseidon):
		# going up with its loads (the foundation, a third, two thirds, all but finished), done, and its far view
		node.ui.visible = false
		var sanctuary: String = {75: "sanctuary_dionysus", 76: "sanctuary_hermes", 77: "sanctuary_aphrodite", 78: "sanctuary_ares", 79: "sanctuary_hephaestus", 80: "sanctuary_artemis", 81: "sanctuary_apollo", 82: "sanctuary_athena", 83: "sanctuary_atlas", 84: "sanctuary_demeter", 85: "sanctuary_hera", 86: "sanctuary_hades", 87: "sanctuary_poseidon", 88: "sanctuary_zeus", 89: "sanctuary_poseidon_citadel"}[build_view]
		var step: int = {75: 11, 76: 13, 77: 15, 78: 14, 79: 14, 80: 17, 81: 17, 82: 17, 83: 15, 84: 19, 85: 21, 86: 22, 87: 22, 88: 25, 89: 21}[build_view]
		var row: int = 20 if build_view == 89 else 16 if build_view == 88 else 15 if build_view == 83 else 14 if build_view in [82, 84, 85, 86, 87] else (12 if build_view in [80, 81] else (10 if build_view in [78, 79] else 8))  # the plot's depth and a gap
		# the front row's north edge: the back row stays on the far shore (rows 28-57, SHOWCASE_SHIFT) for the deep plots
		var base: int = {80: 40, 81: 40, 82: 43, 83: 43, 84: 43, 85: 43, 86: 43, 87: 43, 88: 44, 89: 48}.get(build_view, 33)
		var phases := [node.SANCTUARY_FOUNDATION, 0.45, 0.75, 0.99, 1.0, 1.0]
		for i in phases.size():
			var sm := MeshInstance3D.new()
			sm.mesh = node._model(sanctuary + ("_lod1" if i == 5 else ""))
			sm.material_override = node._model_material(sanctuary)
			sm.position = Vector3((i % 3) * step, 0, base - (i / 3) * row)
			node.add_child(sm)
			node._set_look(sm, {"age_days": 40, "type": sanctuary})
			sm.set_instance_shader_parameter("build", phases[i])
		if zoom == 0.0:
			node.cam_target = Vector3({75: 16.0, 76: 19.0, 77: 22.0, 78: 21.0, 79: 21.0, 80: 25.0, 81: 25.0, 82: 25.0, 83: 22.0, 84: 28.0, 85: 30.0, 86: 31.0, 87: 31.0, 88: 37.0, 89: 32.0}[build_view], 0, {80: 39.0, 81: 39.0, 82: 42.0, 83: 42.0, 84: 42.0, 85: 42.0, 86: 42.0, 87: 42.0, 88: 44.0, 89: 48.0}.get(build_view, 33.0))
			node.cam.size = {75: 26.0, 76: 30.0, 77: 34.0, 78: 36.0, 79: 36.0, 80: 42.0, 81: 42.0, 82: 46.0, 83: 46.0, 84: 50.0, 85: 54.0, 86: 56.0, 87: 56.0, 88: 64.0, 89: 66.0}[build_view]
			node._place_camera()
	elif build_view == 74:  # the Hero's Hall (docs/STYL-BUDOWLI.md ch. 77): the waiting hall and the eight heroes' halls in
		# front, their far views behind
		node.ui.visible = false
		var halls: Array = ["heros_hall"]
		for h in node.HERO_STATUES:
			halls.append("heros_hall_" + h)
		for i in halls.size():
			for row in 2:
				var hm := MeshInstance3D.new()
				hm.mesh = node._model(halls[i] + ["", "_lod1"][row])
				hm.material_override = node._model_material(halls[i])
				hm.position = Vector3(i * 5, 0, 33 - row * 5)
				node.add_child(hm)
				node._set_look(hm, {"age_days": 40, "type": "heros_hall"})
		if zoom == 0.0:
			node.cam_target = Vector3(22.0, 0, 33.0)
			node.cam.size = 26.0
			node._place_camera()
	elif build_view == 72:  # the commemorative monument's nine stories (docs/STYL-BUDOWLI.md ch. 72, 75): the detailed
		# models in the front row, their far views behind
		node.ui.visible = false
		var mstories: Array = node.BUILDING_STORIES["commemorative_monument"]
		for i in mstories.size():
			for row in 2:
				var mm := MeshInstance3D.new()
				mm.mesh = node._model("commemorative_monument_" + mstories[i] + ["", "_lod1"][row])
				mm.material_override = node._model_material("commemorative_monument_" + mstories[i])
				mm.position = Vector3(i * 4, 0, 33 - row * 4)
				node.add_child(mm)
				node._set_look(mm, {"age_days": 40, "type": "commemorative_monument"})
		if zoom == 0.0:
			node.cam_target = Vector3(18.0, 0, 33.0)
			node.cam.size = 22.0
			node._place_camera()
	elif build_view == 71:  # Atlantean decorations (tools/blender/bo_atlantis_ae.py, docs/STYL-BUDOWLI.md ch. 73-74): a row
		# per building, its three stories and the first one's far view; the water moving where there is some
		node.ui.visible = false
		var arows := [["bird_bath", 1], ["short_obelisk", 1], ["tall_obelisk", 1], ["water_park", 2], ["shell_garden", 2],
			["sundial", 2], ["dolphin_sculpture", 3], ["orrery", 3], ["spring", 3], ["topiary", 3], ["stone_circle", 4]]
		var az := 29.0
		for r in arows:
			var size: int = r[1]
			var stories: Array = node.BUILDING_STORIES[r[0]]
			for i in 4:
				var story: String = stories[min(i, 2)]
				var aname: String = r[0] + "_" + story + ("_lod1" if i == 3 else "")
				var am := MeshInstance3D.new()
				am.mesh = node._model(aname)
				am.material_override = node._model_material(r[0] + "_" + story)
				am.position = Vector3(1 + i * (size + 1.0), 0, az)
				node.add_child(am)
				node._set_look(am, {"age_days": 40, "type": r[0], "workers": 0})
			az += size + 1.0
		if zoom == 0.0:
			node.cam_target = Vector3(9.0, 0, 44.0)
			node.cam.size = 26.0
			node._place_camera()
	elif build_view == 67:  # baths (tools/blender/bo_baths.py, docs/STYL-BUDOWLI.md ch. 68): the three stories with their
		# water running, their far views
		node.ui.visible = false
		var bstories := ["labrum", "shell", "towels"]
		for i in bstories.size():
			for row in 2:
				var bname: String = "baths_" + bstories[i] + ["", "_lod1"][row]
				var bm := MeshInstance3D.new()
				bm.mesh = node._model(bname)
				bm.material_override = node._model_material("baths_" + bstories[i])
				bm.position = Vector3(1 + i * 5, 0, 31 + row * 5)
				node.add_child(bm)
				node._set_look(bm, {"age_days": 40, "type": "baths", "workers": 0})
		if zoom == 0.0:
			node.cam_target = Vector3(8.0, 0, 35.0)
			node.cam.size = 16.0
			node._place_camera()
	elif build_view == 64:  # museums (tools/blender/bo_museum.py, docs/STYL-BUDOWLI.md ch. 65): the two stories with the
		# dial at two moments of its turn, their far views and ruins
		node.ui.visible = false
		var mstories := ["ketos", "vases"]
		for i in mstories.size():
			for row in 3:
				var mname: String = "museum_" + mstories[i] + ["", "_lod1", "_ruin"][row]
				var mm := MeshInstance3D.new()
				mm.mesh = node._model(mname)
				mm.material_override = node._ruin_material(mname) if row == 2 else node._model_material("museum_" + mstories[i])
				mm.position = Vector3(1 + i * 6.5, 0, 30.5 + row * 6.5)
				node.add_child(mm)
				node._set_look(mm, {"age_days": 40, "type": "museum", "workers": 50})
				mm.set_instance_shader_parameter("loop_at", [0.5, 4.0, 8.0][i])
		if zoom == 0.0:
			node.cam_target = Vector3(7.5, 0, 39.5)
			node.cam.size = 22.0
			node._place_camera()
	elif build_view == 63:  # inventors' workshops (tools/blender/bo_inventors.py, docs/STYL-BUDOWLI.md ch. 64): the three
		# stories at work (the wheel, the wings and the dove at three moments; the pump's pistons, the automaton's doors
		# open and its figure turning, the hodometer rolled east), their far views and ruins
		node.ui.visible = false
		var istories := ["pump", "automaton", "hodometer"]
		for i in istories.size():
			for row in 3:
				var iname: String = "inventors_workshop_" + istories[i] + ["", "_lod1", "_ruin"][row]
				var im := MeshInstance3D.new()
				im.mesh = node._model(iname)
				im.material_override = node._ruin_material(iname) if row == 2 else node._model_material("inventors_workshop_" + istories[i])
				im.position = Vector3(1 + i * 5.0, 0, 35 + row * 5.0)
				node.add_child(im)
				node._set_look(im, {"age_days": 40, "type": "inventors_workshop", "workers": 9})
				im.set_instance_shader_parameter("loop_at", [0.4, 1.9, 3.3][i])
		if zoom == 0.0:
			node.cam_target = Vector3(8.0, 0, 43.0)
			node.cam.size = 16.0
			node._place_camera()
	elif build_view == 62:  # laboratories (tools/blender/bo_laboratory.py, docs/STYL-BUDOWLI.md ch. 63): the three stories
		# at work (the wheel, the gears and the ball at three moments), their far views and ruins
		node.ui.visible = false
		var ustories := ["screw", "clock", "organ"]
		for i in ustories.size():
			for row in 3:
				var uname: String = "laboratory_" + ustories[i] + ["", "_lod1", "_ruin"][row]
				var um := MeshInstance3D.new()
				um.mesh = node._model(uname)
				um.material_override = node._ruin_material(uname) if row == 2 else node._model_material("laboratory_" + ustories[i])
				um.position = Vector3(1 + i * 5.0, 0, 35 + row * 5.0)
				node.add_child(um)
				node._set_look(um, {"age_days": 40, "type": "laboratory", "workers": 9})
				um.set_instance_shader_parameter("loop_at", [1.0, 3.0, 6.5][i])
		if zoom == 0.0:
			node.cam_target = Vector3(9.0, 0, 43.0)
			node.cam.size = 17.0
			node._place_camera()
	elif build_view == 61:  # universities (tools/blender/bo_university.py, docs/STYL-BUDOWLI.md ch. 62): the three stories
		# at work (the wandering stars at three moments of their rounds), their far views and ruins
		node.ui.visible = false
		var ustories := ["dioptra", "collection", "herbs"]
		for i in ustories.size():
			for row in 3:
				var uname: String = "university_" + ustories[i] + ["", "_lod1", "_ruin"][row]
				var um := MeshInstance3D.new()
				um.mesh = node._model(uname)
				um.material_override = node._ruin_material(uname) if row == 2 else node._model_material("university_" + ustories[i])
				um.position = Vector3(1 + i * 4.0, 0, 40 + row * 4.0)
				node.add_child(um)
				node._set_look(um, {"age_days": 40, "type": "university", "workers": 12})
				um.set_instance_shader_parameter("loop_at", [1.0, 4.0, 8.5][i])
		if zoom == 0.0:
			node.cam_target = Vector3(7.0, 0, 46.0)
			node.cam.size = 14.0
			node._place_camera()
	elif build_view == 60:  # libraries (tools/blender/bo_library.py, docs/STYL-BUDOWLI.md ch. 61): the three stories at
		# work (the roll at three moments of its winding), their far views and ruins
		node.ui.visible = false
		var lstories := ["scribe", "papyrus", "map"]
		for i in lstories.size():
			for row in 3:
				var lname: String = "bibliotheke_" + lstories[i] + ["", "_lod1", "_ruin"][row]
				var lm := MeshInstance3D.new()
				lm.mesh = node._model(lname)
				lm.material_override = node._ruin_material(lname) if row == 2 else node._model_material("bibliotheke_" + lstories[i])
				lm.position = Vector3(1 + i * 3.0, 0, 40 + row * 3.0)
				node.add_child(lm)
				node._set_look(lm, {"age_days": 40, "type": "bibliotheke", "workers": 5})
				lm.set_instance_shader_parameter("loop_at", [1.0, 2.7, 4.5][i])
		if zoom == 0.0:
			node.cam_target = Vector3(4.0, 0, 43.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 59:  # stadiums (tools/blender/bo_stadium.py, docs/STYL-BUDOWLI.md ch. 60): the three stories at
		# work (the starting gate shut, falling, down), their far views and ruins
		node.ui.visible = false
		var sstories := ["apollo", "prizes", "judges"]
		for i in sstories.size():
			for row in 3:
				var sname: String = "stadium_" + sstories[i] + ["", "_lod1", "_ruin"][row]
				var sm := MeshInstance3D.new()
				sm.mesh = node._model(sname)
				sm.material_override = node._ruin_material(sname) if row == 2 else node._model_material("stadium_" + sstories[i])
				sm.position = Vector3(1 + i * 11.0, 0, 38 + row * 6.0)
				node.add_child(sm)
				node._set_look(sm, {"age_days": 40, "type": "stadium", "workers": 45})
				sm.set_instance_shader_parameter("loop_at", [1.0, 2.7, 4.5][i])
		if zoom == 0.0:
			node.cam_target = Vector3(17.0, 0, 46.0)
			node.cam.size = 18.0
			node._place_camera()
	elif build_view == 58:  # theatres (tools/blender/bo_theater.py, docs/STYL-BUDOWLI.md ch. 59): the three stories at
		# work (the periaktoi at three moments of their turn), their far views and ruins
		node.ui.visible = false
		var tstories := ["dionysus", "masks", "mechane"]
		for i in tstories.size():
			for row in 3:
				var tname: String = "theater_" + tstories[i] + ["", "_lod1", "_ruin"][row]
				var tm := MeshInstance3D.new()
				tm.mesh = node._model(tname)
				tm.material_override = node._ruin_material(tname) if row == 2 else node._model_material("theater_" + tstories[i])
				tm.position = Vector3(1 + i * 6.0, 0, 38 + row * 6.0)
				node.add_child(tm)
				node._set_look(tm, {"age_days": 40, "type": "theater", "workers": 18})
				tm.set_instance_shader_parameter("loop_at", [0.4, 3.0, 5.7][i])
		if zoom == 0.0:
			node.cam_target = Vector3(9.5, 0, 46.0)
			node.cam.size = 20.0
			node._place_camera()
	elif build_view == 57:  # drama schools (tools/blender/bo_drama.py, docs/STYL-BUDOWLI.md ch. 58): the three stories at
		# work (the periaktoi at three moments of their turn), their far views and ruins
		node.ui.visible = false
		var gstories := ["dionysus", "masks", "choregic"]
		for i in gstories.size():
			for row in 3:
				var gname: String = "drama_school_" + gstories[i] + ["", "_lod1", "_ruin"][row]
				var gm := MeshInstance3D.new()
				gm.mesh = node._model(gname)
				gm.material_override = node._ruin_material(gname) if row == 2 else node._model_material("drama_school_" + gstories[i])
				gm.position = Vector3(1 + i * 4.0, 0, 40 + row * 4.0)
				node.add_child(gm)
				node._set_look(gm, {"age_days": 40, "type": "drama_school", "workers": 10})
				gm.set_instance_shader_parameter("loop_at", [0.4, 3.0, 5.7][i])
		if zoom == 0.0:
			node.cam_target = Vector3(7.0, 0, 46.0)
			node.cam.size = 14.0
			node._place_camera()
	elif build_view == 56:  # gymnasiums (tools/blender/bo_gymnasium.py, docs/STYL-BUDOWLI.md ch. 57): the three stories at
		# work (the sack at three moments of its swing), their far views and ruins
		node.ui.visible = false
		var gstories := ["loutron", "discus", "oil"]
		for i in gstories.size():
			for row in 3:
				var gname: String = "gymnasium_" + gstories[i] + ["", "_lod1", "_ruin"][row]
				var gm := MeshInstance3D.new()
				gm.mesh = node._model(gname)
				gm.material_override = node._ruin_material(gname) if row == 2 else node._model_material("gymnasium_" + gstories[i])
				gm.position = Vector3(1 + i * 4.0, 0, 40 + row * 4.0)
				node.add_child(gm)
				node._set_look(gm, {"age_days": 40, "type": "gymnasium", "workers": 7})
				gm.set_instance_shader_parameter("loop_at", [0.5, 1.5, 4.5][i])
		if zoom == 0.0:
			node.cam_target = Vector3(7.0, 0, 46.0)
			node.cam.size = 14.0
			node._place_camera()
	elif build_view == 55:  # podiums (tools/blender/bo_podium.py, docs/STYL-BUDOWLI.md ch. 56): the three stories at
		# work (the water clock at three moments), their far views and ruins
		node.ui.visible = false
		var pstories := ["olive", "teacher", "tripod"]
		for i in pstories.size():
			for row in 3:
				var pname: String = "podium_" + pstories[i] + ["", "_lod1", "_ruin"][row]
				var pm := MeshInstance3D.new()
				pm.mesh = node._model(pname)
				pm.material_override = node._ruin_material(pname) if row == 2 else node._model_material("podium_" + pstories[i])
				pm.position = Vector3(1 + i * 3.0, 0, 40 + row * 3.0)
				node.add_child(pm)
				node._set_look(pm, {"age_days": 40, "type": "podium", "workers": 4})
				pm.set_instance_shader_parameter("loop_at", [1.5, 6.6, 7.0][i])
		if zoom == 0.0:
			node.cam_target = Vector3(5.0, 0, 44.0)
			node.cam.size = 10.0
			node._place_camera()
	elif build_view == 49:  # tax offices (tools/blender/bo_tax.py, docs/STYL-BUDOWLI.md ch. 50): the three stories at
		# work (the balance swinging), their far views and ruins
		node.ui.visible = false
		var tstories := ["abacus", "boards", "plouton"]
		for i in tstories.size():
			for row in 3:
				var tname: String = "tax_office_" + tstories[i] + ["", "_lod1", "_ruin"][row]
				var tm := MeshInstance3D.new()
				tm.mesh = node._model(tname)
				tm.material_override = node._ruin_material(tname) if row == 2 else node._model_material("tax_office_" + tstories[i])
				tm.position = Vector3(1 + i * 3.0, 0, 40 + row * 3.0)
				node.add_child(tm)
				node._set_look(tm, {"age_days": 40, "type": "tax_office", "workers": 8})
				tm.set_instance_shader_parameter("loop_at", [0.3, 1.1, 1.9][i])
		if zoom == 0.0:
			node.cam_target = Vector3(5.0, 0, 44.0)
			node.cam.size = 11.0
			node._place_camera()
	elif build_view == 48:  # the palace (tools/blender/bo_palace.py, docs/STYL-BUDOWLI.md ch. 49): the three stories
		# (founder, city, patron) with their pennants flying; the far view, the ruin and the palace turned 6x9 (front east)
		node.ui.visible = false
		var pstories := ["founder", "city", "patron"]
		for i in pstories.size():
			var pname: String = "palace_" + pstories[i]
			var pm := MeshInstance3D.new()
			pm.mesh = node._model(pname)
			pm.material_override = node._model_material(pname)
			pm.position = Vector3(1 + i * 10.0, 0, 40)
			node.add_child(pm)
			node._set_look(pm, {"age_days": 40, "type": "palace"})
			pm.set_instance_shader_parameter("loop_at", [0.3, 1.1, 1.9][i])
		for k in 3:  # the far view, the ruin, turned a quarter (core city.cpp: an odd rotation swaps it to 6x9)
			var pname2: String = "palace" + ["_lod1", "_ruin", ""][k]
			var p2 := MeshInstance3D.new()
			p2.mesh = node._model(pname2)
			p2.material_override = node._ruin_material(pname2) if k == 1 else node._model_material("palace")
			if k == 2:
				p2.transform = Transform3D(Basis(Vector3.UP, node.palace_turn(1) * PI / 2.0), Vector3(22, 0, 48 + 9))
			else:
				p2.position = Vector3(1 + k * 10.0, 0, 48)
			node.add_child(p2)
			node._set_look(p2, {"age_days": 40, "type": "palace"})
		if zoom == 0.0:
			node.cam_target = Vector3(15.0, 0, 47.0)
			node.cam.size = 26.0
			node._place_camera()
	elif build_view == 47:  # frigate wharves (tools/blender/bo_wharf.py kind "frigate", docs/STYL-BUDOWLI.md ch. 48a):
		# the three stories with her keel, her ribs and her planking; finished with her orichalc (the siphon), launched;
		# a far view, a ruin; the frigate on a patch of sea with and without her fire, her far view
		node.ui.visible = false
		var fstories := ["beacon", "shrine", "figurehead"]
		var fstates := [[{"wood": 4, "armor": 4, "orichalc": 1}, 0, 0.1], [{"wood": 4, "armor": 4}, 0, 0.3],
			[{"wood": 4, "armor": 3, "orichalc": 1}, 0, 0.6]]
		for i in fstories.size():
			var fname: String = "frigate_wharf_" + fstories[i]
			var fm := MeshInstance3D.new()
			fm.mesh = node._model(fname)
			fm.material_override = node._model_material(fname)
			fm.position = Vector3(1 + i * 4.0, 0, 41)
			node.add_child(fm)
			node._set_look(fm, {"age_days": 40, "workers": 100})
			fm.set_instance_shader_parameter("loop_at", [0.5, 2.0, 3.5][i])
			fm.set_instance_shader_parameter("store", node.frigate_slots(fstates[i][0], fstates[i][1], fstates[i][2]))
		for k in 4:  # finished with orichalc, launched, the far view finished, the ruin
			var fname2: String = "frigate_wharf_beacon" + ["", "", "_lod1", "_ruin"][k]
			var f2 := MeshInstance3D.new()
			f2.mesh = node._model(fname2)
			f2.material_override = node._ruin_material(fname2) if k == 3 else node._model_material("frigate_wharf_beacon")
			f2.position = Vector3(1 + k * 4.0, 0, 45.5)
			node.add_child(f2)
			node._set_look(f2, {"age_days": 40, "workers": 100})
			if k < 3:
				f2.set_instance_shader_parameter("store", node.frigate_slots({"wood": 4, "armor": 1 if k == 1 else 4,
					"orichalc": 0 if k == 1 else 1}, 1 if k == 1 else 0, 0.0 if k == 1 else 0.9))
		var fpool := MeshInstance3D.new()  # a patch of sea, raised with her by the water's depth (as in view 46)
		var fpool_box := BoxMesh.new()
		fpool_box.size = Vector3(13.0, 0.1, 3.6)
		var fpool_mat := StandardMaterial3D.new()
		fpool_mat.albedo_color = node.TERRAIN_COLORS["water"]
		fpool_box.material = fpool_mat
		fpool.mesh = fpool_box
		fpool.position = Vector3(1 + 6.5, -0.04, 51.5)
		node.add_child(fpool)
		for k in 3:  # with her fire, without, her far view
			var sea := MeshInstance3D.new()
			sea.mesh = node._model("frigate" + ["", "", "_lod1"][k])
			sea.material_override = node._model_material("frigate")
			sea.position = Vector3(1 + k * 4.2, 0.15, 50)
			node.add_child(sea)
			sea.set_instance_shader_parameter("build", 1.0)
			sea.set_instance_shader_parameter("working", 1.0)
			sea.set_instance_shader_parameter("store", node.ship_fire_slots({"atlantean_fire": 1 if k != 1 else 0}))
		if zoom == 0.0:
			node.cam_target = Vector3(8.0, 0, 45.0)
			node.cam.size = 18.0
			node._place_camera()
	elif build_view == 45:  # chariot works (tools/blender/bo_chariots.py, docs/STYL-BUDOWLI.md ch. 47): the three
		# stories with 1, 2 and 3 pieces of wood and horses and 1, 3 and 4 chariots, a far view, a ruin
		node.ui.visible = false
		var cstories := ["prize", "wheels", "yokes"]
		for i in cstories.size():
			var name: String = "chariot_factory_" + cstories[i]
			var mi := MeshInstance3D.new()
			mi.mesh = node._model(name)
			mi.material_override = node._model_material(name)
			mi.position = Vector3(1 + i * 5.0, 0, 41)
			node.add_child(mi)
			node._set_look(mi, {"age_days": 40, "workers": 30})
			mi.set_instance_shader_parameter("loop_at", [0.5, 1.5, 2.5][i])
			mi.set_instance_shader_parameter("store", node.chariot_slots({"wood": i + 1, "horses": i + 1}, [1, 3, 4][i]))
		for k in 2:
			var name2: String = "chariot_factory_prize" + ["_lod1", "_ruin"][k]
			var m2 := MeshInstance3D.new()
			m2.mesh = node._model(name2)
			m2.material_override = node._ruin_material(name2) if k == 1 else node._model_material("chariot_factory_prize")
			m2.position = Vector3(1 + k * 5.0, 0, 46)
			node.add_child(m2)
			node._set_look(m2, {"age_days": 40, "workers": 30})
		if zoom == 0.0:
			node.cam_target = Vector3(8.0, 0, 45.0)
			node.cam.size = 18.0
			node._place_camera()
	elif build_view == 44:  # horse ranches (tools/blender/bo_ranch.py, docs/STYL-BUDOWLI.md ch. 46): the three stories
		# with 1, 3 and 4 sacks of wheat and 1, 2 and 3 horses in the yard, their enclosures with 1, 4 and 6 horses on the east, south and west, a far
		# view, a ruin
		node.ui.visible = false
		var hstories := ["poseidon", "chariot", "harness"]
		for i in hstories.size():
			var name: String = "horse_ranch_" + hstories[i]
			var mi := MeshInstance3D.new()
			mi.mesh = node._model(name)
			mi.material_override = node._model_material(name)
			var at := Vector3(1 + i * 9.0, 0, 41)
			mi.position = at
			node.add_child(mi)
			node._set_look(mi, {"age_days": 40, "workers": 15})
			mi.set_instance_shader_parameter("loop_at", [0.5, 2.5, 4.5][i])
			mi.set_instance_shader_parameter("store", node.ranch_slots({"wheat": [100, 300, 400][i]}, [20, 50, 100][i]))
			var r: Rect2i = node.enclosure_rect(0, 0, i)
			var enc := MeshInstance3D.new()
			enc.mesh = node._model("horse_ranch_enclosure")
			enc.material_override = node._model_material("horse_ranch_enclosure")
			var basis := Basis(Vector3.UP, node.enclosure_turn(i) * PI / 2.0)
			var centre := at + Vector3(r.position.x + 1.5, 0, r.position.y + 1.5)
			enc.transform = Transform3D(basis, centre - basis * Vector3(1.5, 0, 1.5))
			node.add_child(enc)
			node._set_look(enc, {"age_days": 40, "workers": 15})
			enc.set_instance_shader_parameter("store", node.enclosure_slots([1, 4, 6][i]))
		for k in 2:
			var name2: String = "horse_ranch_poseidon" + ["_lod1", "_ruin"][k]
			var m2 := MeshInstance3D.new()
			m2.mesh = node._model(name2)
			m2.material_override = node._ruin_material(name2) if k == 1 else node._model_material("horse_ranch_poseidon")
			m2.position = Vector3(1 + k * 9.0, 0, 50)
			node.add_child(m2)
			node._set_look(m2, {"age_days": 40, "workers": 15})
		if zoom == 0.0:
			node.cam_target = Vector3(14.0, 0, 46.0)
			node.cam.size = 26.0
			node._place_camera()
	elif build_view == 43:  # orichalc refineries (tools/blender/bo_refinery.py, docs/STYL-BUDOWLI.md ch. 45): the three
		# stories with 1, 2 and 3 trips of ore and 1, 3 and 4 loads of orichalc, far views, ruins
		node.ui.visible = false
		var rstories := ["trident", "scales", "shell"]
		for i in rstories.size():
			for row in 3:
				var name: String = "refinery_" + rstories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material("refinery_" + rstories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 16})
				if row < 2:
					mi.set_instance_shader_parameter("loop_at", [0.3, 1.3, 2.6][i])
					mi.set_instance_shader_parameter("store", node.extraction_slots("orichalc", {"orichalc": [25, 50, 75][i]},
						[1, 3, 4][i]))
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 44.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 42:  # black marble workshops (tools/blender/bo_blackmarble.py, docs/STYL-BUDOWLI.md ch. 44): the
		# three stories with the block at 8, 6 and 4 slabs and 1, 3 and 4 loads waiting, far views, ruins
		node.ui.visible = false
		var bstories := ["obelisk", "inlay", "vessels"]
		for i in bstories.size():
			for row in 3:
				var name: String = "black_marble_workshop_" + bstories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material("black_marble_workshop_" + bstories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 15})
				if row < 2:
					mi.set_instance_shader_parameter("loop_at", [0.5, 2.5, 4.5][i])
					mi.set_instance_shader_parameter("store", node.masonry_slots([1, 3, 4][i], [0.0, 32.0, 64.0][i], true,
						"black_marble"))
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 44.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 41:  # artisans' guilds (tools/blender/bo_guild.py, docs/STYL-BUDOWLI.md ch. 42): the three
		# stories at three moments of the crane's lift, far views, ruins
		node.ui.visible = false
		var gstories := ["plans", "model", "tools"]
		for i in gstories.size():
			for row in 3:
				var name: String = "artisans_guild_" + gstories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material("artisans_guild_" + gstories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 25})
				if row < 2:
					mi.set_instance_shader_parameter("loop_at", [0.5, 3.5, 5.5][i])
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 44.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 40:  # observatories (tools/blender/bo_observatory.py, docs/STYL-BUDOWLI.md ch. 41): the three
		# stories working at three moments of the armillary sphere's turn, far views, ruins
		node.ui.visible = false
		var ostories := ["apollo", "sundial", "globe"]
		for i in ostories.size():
			for row in 3:
				var name: String = "observatory_" + ostories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material("observatory_" + ostories[i])
				mi.position = Vector3(1 + i * 6.0, 0, 39 + row * 6.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 18})
				if row < 2:
					mi.set_instance_shader_parameter("loop_at", [0.4, 2.6, 5.2][i])
		if zoom == 0.0:
			node.cam_target = Vector3(9.0, 0, 46.0)
			node.cam.size = 22.0
			node._place_camera()
	elif build_view == 39:  # armories (tools/blender/bo_armory.py, docs/STYL-BUDOWLI.md ch. 40): the three stories
		# with 1, 2 and 3 loads of bronze and 1, 2 and 4 sets of armour waiting, far views, ruins
		node.ui.visible = false
		var astories := ["panoply", "hephaestus", "spears"]
		for i in astories.size():
			for row in 3:
				var name: String = "armory_" + astories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material("armory_" + astories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 18})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.armory_slots([1, 2, 3][i], [1, 2, 4][i]))
					mi.set_instance_shader_parameter("loop_at", [0.4, 1.2, 2.6][i])
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 44.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 38:  # sculpture studios (tools/blender/bo_sculptor.py, docs/STYL-BUDOWLI.md ch. 39): the three
		# stories with 1, 3 and 4 loads of bronze and 0, 1 and 2 statues waiting, far views, ruins
		node.ui.visible = false
		var sstories := ["hephaestus", "bust", "mould"]
		for i in sstories.size():
			for row in 3:
				var name: String = "sculpture_studio_" + sstories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"sculpture_studio_" + sstories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 18})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.sculpture_slots([1, 3, 4][i], [0, 1, 2][i]))
					mi.set_instance_shader_parameter("loop_at", [0.4, 1.2, 2.6][i])
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 44.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 37:  # mints (tools/blender/bo_mint.py, docs/STYL-BUDOWLI.md ch. 38): the three stories with 50,
		# 200 and 300 units of silver at three moments of the loop, far views, ruins
		node.ui.visible = false
		var mstories2 := ["owl", "scales", "hades"]
		for i in mstories2.size():
			for row in 3:
				var name: String = "mint_" + mstories2[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material("mint_" + mstories2[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 15})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.mint_slots({"silver": [50, 200, 300][i]}))
					mi.set_instance_shader_parameter("loop_at", [0.4, 1.2, 2.6][i])
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 44.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 36:  # foundries (tools/blender/bo_foundry.py, docs/STYL-BUDOWLI.md ch. 37): the three stories
		# with 1, 2 and 3 baskets of ore and 1, 3 and 4 loads of bronze at three moments of the loop, far views, ruins
		node.ui.visible = false
		var fstories := ["tripod", "moulds", "hephaestus"]
		for i in fstories.size():
			for row in 3:
				var name: String = "foundry_" + fstories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"foundry_" + fstories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 15})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.extraction_slots("bronze", {"bronze": [25, 50, 75][i]},
						[1, 3, 4][i]))
					mi.set_instance_shader_parameter("loop_at", [0.4, 1.2, 2.6][i])
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 44.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 35:  # timber mills (tools/blender/bo_timber.py, docs/STYL-BUDOWLI.md ch. 36): the three stories
		# with 1, 2 and 3 trips of logs and 1, 3 and 4 loads of sawn timber at three moments of the loop, far views, ruins
		node.ui.visible = false
		var tstories := ["wheel", "rib", "artemis"]
		for i in tstories.size():
			for row in 3:
				var name: String = "timber_mill_" + tstories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"timber_mill_" + tstories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 12})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.timber_slots({"wood": [25, 50, 75][i]}, [1, 3, 4][i]))
					mi.set_instance_shader_parameter("loop_at", [0.4, 1.2, 2.6][i])
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 44.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 34:  # masonry shops (tools/blender/bo_masonry.py, docs/STYL-BUDOWLI.md ch. 35): the three stories
		# with the block at 8, 6 and 4 slabs and 1, 3 and 4 loads of marble at three moments of the loop, far views, ruins
		node.ui.visible = false
		var mstories := ["capital", "stele", "atlas"]
		for i in mstories.size():
			for row in 3:
				var name: String = "masonry_shop_" + mstories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"masonry_shop_" + mstories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 15})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.masonry_slots([1, 3, 4][i], [0.0, 32.0, 64.0][i], true))
					mi.set_instance_shader_parameter("loop_at", [0.4, 1.2, 2.6][i])
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 44.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 33:  # corrals and cattle (tools/blender/bo_corral.py, docs/STYL-BUDOWLI.md ch. 34): the three
		# stories with 1, 3 and 5 haunches of beef and 1, 2 and 3 cows in the pen at three moments of the loop, far
		# views, ruins; the cattle in their
		# three coats and the bull, close and far
		node.ui.visible = false
		var ostories := ["hera", "calf", "yoke"]
		for i in ostories.size():
			for row in 3:
				var name: String = "corral_" + ostories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"corral_" + ostories[i])
				mi.position = Vector3(1 + i * 5.0, 0, 38 + row * 5.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 25})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.corral_slots([1, 3, 5][i], [1, 2, 3][i]))
					mi.set_instance_shader_parameter("loop_at", [0.4, 1.2, 2.6][i])
		var coats := ["cattle_brown", "cattle_black", "cattle_fawn", "cattle_bull"]
		for k in 8:
			var ct := MeshInstance3D.new()
			ct.mesh = node._model(coats[k % 4] + ("" if k < 4 else "_lod1"))
			ct.material_override = node._model_material(coats[k % 4])
			ct.position = Vector3(1 + (k % 4) * 1.5, 0, 53.5 + (k / 4) * 1.4)
			node.add_child(ct)
			node._set_look(ct, {"age_days": 40, "workers": 1})
			ct.set_instance_shader_parameter("loop_at", 0.7 * k)
		if zoom == 0.0:
			node.cam_target = Vector3(7.5, 0, 46.0)
			node.cam.size = 16.0
			node._place_camera()
	elif build_view == 32:  # dairies and goats (tools/blender/bo_dairy.py, docs/STYL-BUDOWLI.md ch. 33): the three stories
		# with 1, 3 and 5 pairs of cheeses at three moments of the loop, far views, ruins; a row of goats milked and full
		node.ui.visible = false
		var dstories := ["whey", "pan", "kids"]
		for i in dstories.size():
			for row in 3:
				var name: String = "dairy_" + dstories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"dairy_" + dstories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 8})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.crate_slots("cheese", [1, 3, 5][i]))
					mi.set_instance_shader_parameter("loop_at", [0.4, 1.2, 2.6][i])
		for k in 4:
			var gt := MeshInstance3D.new()
			gt.mesh = node._model("goat" if k < 2 else "goat_lod1")
			gt.material_override = node._model_material("goat")
			gt.position = Vector3(1 + (k % 2) * 1.4, 0, 50 + (k / 2) * 1.3)
			node.add_child(gt)
			node._set_look(gt, {"age_days": 40, "workers": 1})
			gt.set_instance_shader_parameter("store", node.goat_slots([0.1, 0.9][k % 2]))
			gt.set_instance_shader_parameter("loop_at", 0.9 * k)
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 46.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 31:  # carding sheds and sheep (tools/blender/bo_carding.py, docs/STYL-BUDOWLI.md ch. 32): the three
		# stories with 1, 3 and 5 bales at three moments of the loop, far views, ruins; a row of sheep shorn, half, full
		node.ui.visible = false
		var cstories := ["dyes", "loom", "athena"]
		for i in cstories.size():
			for row in 3:
				var name: String = "carding_shed_" + cstories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"carding_shed_" + cstories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 8})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.crate_slots("fleece", [1, 3, 5][i]))
					mi.set_instance_shader_parameter("loop_at", [0.4, 1.2, 2.6][i])
		for k in 6:
			var sh := MeshInstance3D.new()
			sh.mesh = node._model("sheep" if k < 3 else "sheep_lod1")
			sh.material_override = node._model_material("sheep")
			sh.position = Vector3(1 + (k % 3) * 1.4, 0, 50 + (k / 3) * 1.3)
			node.add_child(sh)
			node._set_look(sh, {"age_days": 40, "workers": 1})
			sh.set_instance_shader_parameter("store", node.sheep_slots([0.1, 0.5, 0.9][k % 3]))
			sh.set_instance_shader_parameter("loop_at", 0.6 * k)
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 46.0)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 30:  # wineries (tools/blender/bo_winery.py, docs/STYL-BUDOWLI.md ch. 31): the three stories
		# with 1/1, 2/3 and 3/4 grapes and wine at three moments of the loop, far views, ruins
		node.ui.visible = false
		var wstories := ["dolia", "raisins", "dionysus"]
		for i in wstories.size():
			for row in 3:
				var name: String = "winery_" + wstories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"winery_" + wstories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 12})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.press_slots([1, 2, 3][i], [1, 3, 4][i], "grapes", "wine"))
					mi.set_instance_shader_parameter("loop_at", [0.4, 2.6, 5.4][i])
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 44.5)
			node.cam.size = 10.5
			node._place_camera()
	elif build_view == 29:  # olive presses (tools/blender/bo_press.py, docs/STYL-BUDOWLI.md ch. 30): the three stories
		# with 1/1, 2/3 and 3/4 olives and oil, far views, ruins
		node.ui.visible = false
		var pstories := ["vats", "pithoi", "pomace"]
		for i in pstories.size():
			for row in 3:
				var name: String = "olive_press_" + pstories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"olive_press_" + pstories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 12})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.press_slots([1, 2, 3][i], [1, 3, 4][i]))
					mi.set_instance_shader_parameter("loop_at", [0.4, 2.6, 3.4][i])  # the beam falling, pressing, wound up
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 44.5)
			node.cam.size = 10.5
			node._place_camera()
	elif build_view == 28:  # growers' lodges (tools/blender/bo_growers.py, docs/STYL-BUDOWLI.md ch. 29): the three
		# stories with 1/1, 3/3 and 5/5 baskets, far views, ruins; olive trees and vines, ripeness 0-5
		node.ui.visible = false
		var gstories := ["athena", "dionysus", "pruning"]
		for i in gstories.size():
			for row in 3:
				var name: String = "growers_lodge_" + gstories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"growers_lodge_" + gstories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 12})
				if row < 2:
					var n: int = [1, 3, 5][i] * 100
					mi.set_instance_shader_parameter("store", node.growers_slots({"olives": n, "grapes": n}))
		for k in 6:  # an olive tree and a vine at each stage
			for j in 2:
				var tr := MeshInstance3D.new()
				var m: String = ["olive_tree", "grapevine"][j]
				tr.mesh = node._model(m)
				tr.material_override = node._model_material(m)
				tr.position = Vector3(1 + k * 1.3, 0, 50.2 + j * 1.3)
				node.add_child(tr)
				node._set_look(tr, {"age_days": 40})
				tr.set_instance_shader_parameter("store", node.tree_slots(k / 5.0))
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 46.5)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 27:  # orange tenders' lodges (tools/blender/bo_orchard.py, docs/STYL-BUDOWLI.md ch. 28): the
		# three stories with 1, 3 and 5 crates waiting, far views, ruins; a row of orange trees, ripeness 0-5
		node.ui.visible = false
		var ostories := ["hera", "nursery", "cart"]
		for i in ostories.size():
			for row in 3:
				var name: String = "orange_tenders_lodge_" + ostories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"orange_tenders_lodge_" + ostories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 12})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.crate_slots("oranges", [1, 3, 5][i]))
		for k in 6:  # the trees, each a tile
			var tr := MeshInstance3D.new()
			tr.mesh = node._model("orange_tree")
			tr.material_override = node._model_material("orange_tree")
			tr.position = Vector3(1 + k * 1.3, 0, 50.5)
			node.add_child(tr)
			node._set_look(tr, {"age_days": 40})
			tr.set_instance_shader_parameter("store", node.tree_slots(k / 5.0))
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 46.0)
			node.cam.size = 11.5
			node._place_camera()
	elif build_view == 26:  # urchin quays (tools/blender/bo_fishery.py, docs/STYL-BUDOWLI.md ch. 26): the three
		# stories with 1, 3 and 5 baskets waiting; far views; ruins
		node.ui.visible = false
		var ustories := ["shrine", "shells", "sponges"]
		for i in ustories.size():
			for row in 3:
				var name: String = "urchin_quay_" + ustories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"urchin_quay_" + ustories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 10})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.urchin_slots([1, 3, 5][i]))
					mi.set_instance_shader_parameter("loop_at", [0.4, 2.6, 3.4][i])  # the beam falling, pressing, wound up
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 44.5)
			node.cam.size = 10.5
			node._place_camera()
	elif build_view == 25:  # fisheries (tools/blender/bo_fishery.py, docs/STYL-BUDOWLI.md ch. 25): the three stories,
		# their boat on its stocks, moored with a load of fish waiting, out fishing; far views; ruins (on the
		# showcase's meadow: the water side over grass)
		node.ui.visible = false
		var stories := ["smoke", "shrine", "salt"]
		var states := [[0, 0, 0.1], [0, 0, 0.6], [1, 1, 1.0]]  # the boat's keel, her bottom planked, moored with fish
		for i in stories.size():
			for row in 3:
				var name: String = "fishery_" + stories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"fishery_" + stories[i])
				mi.position = Vector3(1 + i * 2.8, 0, 41 + row * 3.0)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 10})
				if row < 2:
					mi.set_instance_shader_parameter("store", node.fishery_slots(states[i][0], states[i][1], states[i][2]))
		for i in 3:  # the boat out fishing, her sail furled, half set, set (her build 0.9, 0.95, 1)
			var boat := MeshInstance3D.new()
			boat.mesh = node._model("fishery_boat")
			boat.material_override = node._model_material("fishery_boat")
			boat.position = Vector3(1 + i * 2.8, 0, 50)
			node.add_child(boat)
			boat.set_instance_shader_parameter("build", [0.9, 0.95, 1.0][i])
			boat.set_instance_shader_parameter("working", 1.0)
			boat.set_instance_shader_parameter("loop_at", 0.8 * i)
		if zoom == 0.0:
			node.cam_target = Vector3(4.8, 0, 46.0)
			node.cam.size = 11.5
			node._place_camera()
	elif build_view == 24:  # the expansion's hunting lodges (tools/blender/bo_hunt.py, prey "deer", docs/STYL-BUDOWLI.md
		# ch. 24): the three stories at work, their carts with venison and pork 4+2, 2+0, 1+3; far views; ruins
		node.ui.visible = false
		var stories := ["trophies", "kennel", "hides"]
		var at_s := [0.0, 1.0, 1.75]
		var carts := [{"meat": 400, "pork": 200}, {"meat": 200}, {"meat": 100, "pork": 300}]
		for i in stories.size():
			for row in 3:
				var name: String = "hunting_lodge_" + stories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"hunting_lodge_" + stories[i])
				mi.position = Vector3(1 + i * 2.6, 0, 40 + row * 2.6)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 8})
				if row == 0:
					mi.set_instance_shader_parameter("loop_at", at_s[i])
				if row < 2:
					mi.set_instance_shader_parameter("store", node.lodge_slots(carts[i]))
		if zoom == 0.0:
			node.cam_target = Vector3(4.5, 0, 43.5)
			node.cam.size = 9.0
			node._place_camera()
	elif build_view == 23:  # boar hunters' lodges (tools/blender/bo_hunt.py, docs/STYL-BUDOWLI.md ch. 24): the three
		# stories at work, the cleaver at 0, 1 and 1.75 s of its loop; their far views; their ruins at rest
		node.ui.visible = false
		var stories := ["trophies", "kennel", "hides"]
		var at_s := [0.0, 1.0, 1.75]
		for i in stories.size():
			for row in 3:
				var name: String = "boar_hunters_lodge_" + stories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"boar_hunters_lodge_" + stories[i])
				mi.position = Vector3(1 + i * 2.6, 0, 40 + row * 2.6)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 8})
				if row == 0:
					mi.set_instance_shader_parameter("loop_at", at_s[i])
				if row < 2:  # the meat cart: 4, 2 and 1 loads waiting
					mi.set_instance_shader_parameter("store", node.store_slots({"pork": [4, 2, 1][i]}, ["pork"]))
		if zoom == 0.0:
			node.cam_target = Vector3(4.5, 0, 43.5)
			node.cam.size = 9.0
			node._place_camera()
	elif build_view == 22:  # infirmaries (tools/blender/bo_infirmary.py, docs/STYL-BUDOWLI.md ch. 23): the three
		# stories at work, their paddle at 0, 1.3 and 2.6 s of its loop; their far views; their ruins at rest
		node.ui.visible = false
		var stories := ["herbs", "baths", "votives"]
		for i in stories.size():
			for row in 3:
				var name: String = "infirmary_" + stories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"infirmary_" + stories[i])
				mi.position = Vector3(1 + i * 4.6, 0, 40 + row * 4.6)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 11})
				if row == 0:
					mi.set_instance_shader_parameter("loop_at", 1.3 * i)
		if zoom == 0.0:
			node.cam_target = Vector3(7.5, 0, 46.5)
			node.cam.size = 15.0
			node._place_camera()
	elif build_view == 21:  # watch posts (tools/blender/bo_watch.py, docs/STYL-BUDOWLI.md ch. 22): the three stories
		# manned, their pennant at 0, 0.75 and 1.5 s of its loop; their far views; their ruins at rest
		node.ui.visible = false
		var stories := ["arms", "watchfire", "stocks"]
		for i in stories.size():
			for row in 3:
				var name: String = "watchpost_" + stories[i] + ["", "_lod1", "_ruin"][row]
				var mi := MeshInstance3D.new()
				mi.mesh = node._model(name)
				mi.material_override = node._ruin_material(name) if row == 2 else node._model_material(
					"watchpost_" + stories[i])
				mi.position = Vector3(1 + i * 2.6, 0, 40 + row * 2.6)
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40, "workers": 6})
				if row == 0:
					mi.set_instance_shader_parameter("loop_at", 0.75 * i)
		if zoom == 0.0:
			node.cam_target = Vector3(4.5, 0, 43.5)
			node.cam.size = 9.0
			node._place_camera()
	elif build_view == 19:  # the old farm's well sweep at work (bo_farm.well_sweep, R-020) at 7.4, 8.2 (pouring), 5.5, 0, 1.8
		# and 10.2 s of its loop, the wheat ripe; a row of the farms' ruins at rest (R-018 point 10)
		node.ui.visible = false
		var times := [7.4, 8.2, 5.5, 0.0, 1.8, 10.2]
		for i in times.size():
			var mi := MeshInstance3D.new()
			mi.mesh = node._model("wheat_farm_old")
			mi.material_override = node._model_material("wheat_farm_old")
			mi.position = Vector3(1 + i * 3.4, 0, 47)
			node.add_child(mi)
			node._set_look(mi, {"age_days": 40, "workers": 10})
			mi.set_instance_shader_parameter("store", node.farm_slots(1.0, 100))
			mi.set_instance_shader_parameter("loop_at", times[i])
		var ruins := ["wheat_farm_old_ruin", "carrot_farm_young_ruin", "onion_farm_wealthy_ruin"]
		for i in ruins.size():
			var mi := MeshInstance3D.new()
			mi.mesh = node._model(ruins[i])
			mi.material_override = node._ruin_material(ruins[i])
			mi.position = Vector3(1 + i * 3.4, 0, 50.6)
			node.add_child(mi)
			node._set_look(mi, {"age_days": 40})
		if zoom == 0.0:
			node.cam_target = Vector3(10, 0, 49.5)
			node.cam.size = 12.0
			node._place_camera()
	elif build_view == 12:  # the crane granary's work loop (R-020) at 0, 1.5, 3, 4.5, 6.5, 8.5 s
		node.ui.visible = false
		var times := [0.0, 1.5, 3.0, 4.5, 6.5, 8.5]
		for i in times.size():
			var mi := MeshInstance3D.new()
			mi.mesh = node._model("granary_crane")
			mi.material_override = node._model_material("granary_crane")
			mi.position = Vector3(2 + (i % 3) * 5, 0.2, 40 + (i / 3) * 5)
			node.add_child(mi)
			node._set_look(mi, {"age_days": 40, "workers": 1})
			mi.set_instance_shader_parameter("store", node.store_slots({"wheat": 6, "cheese": 4, "fish": 5}))
			mi.set_instance_shader_parameter("loop_at", times[i])
		if zoom == 0.0:
			node.cam_target = Vector3(9, 0, 44.5)
			node.cam.size = 14.0
			node._place_camera()
	elif build_view == 10:  # a house falling (bo_collapse.py): the fall frame by frame, then each level's ruin
		node.lod_close = true
		node.ui.visible = false
		var name := ("common_housing_%d_%s_ruin" % [ruin_level, ruin_story]) if ruin_story != "" \
			else "common_housing_%d_ruin" % ruin_level
		var times := [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, -1.0]
		var rows := []
		for i in times.size():
			rows.append([name, times[i], Vector2(2 + i * 2.6, 40)])
		for level in 7:
			rows.append(["common_housing_%d_ruin" % (level + 1), -1.0, Vector2(2 + level * 2.6, 44)])
		for r in rows:
			var mi := MeshInstance3D.new()
			mi.mesh = node._model(r[0])
			mi.material_override = node._ruin_material(r[0])
			mi.position = Vector3(r[2].x, 0.2, r[2].y)
			node.add_child(mi)
			mi.set_instance_shader_parameter("collapse", r[1])
			if r[1] > 0.0 and not OS.get_cmdline_user_args().has("dust=0"):  # the fall's dust as it is that long after the start
				var dust: CPUParticles3D = node.make_dust(Vector3(r[2].x + 1.0, 0.2, r[2].y + 1.0), Vector2(2, 2), false)
				dust.preprocess = r[1]
				node.add_child(dust)
			mi.set_instance_shader_parameter("damage", 2.0)
			mi.set_instance_shader_parameter("age", 0.5)
		if zoom == 0.0:
			node.cam_target = Vector3(10, 0, 42.5)
			node.cam.size = 16.0
			node._place_camera()
	elif build_view == 9:  # proportions A (game/models) and B (game/models_b, BO_PROPORTION=B), a person by each
		node.lod_close = true
		node.ui.visible = false
		for n in node.building_nodes.values():  # an empty stage: the city's buildings hidden
			n.visible = false
		for row in 2:
			var h7 := 0.0
			var dir: String = compare[row]
			for level in 7:
				var path := dir + "common_housing_%d.glb" % (level + 1)
				if not ResourceLoader.exists(path):
					continue
				var mesh: Mesh = null
				var sc: Node = (load(path) as PackedScene).instantiate()
				for n in sc.find_children("*", "MeshInstance3D", true, false):
					mesh = (n as MeshInstance3D).mesh
					break
				sc.free()
				# From the side: each level's A and B as a pair; in the game's view: A in one street, B in the next.
				var at := Vector3(4 + level * 5.2 + row * 2.3, 0.2, 40) if side else Vector3(4 + level * 2.9, 0.2, 36 + row * 7)
				var mi := MeshInstance3D.new()
				mi.mesh = mesh
				mi.material_override = node._building_material()
				mi.position = at
				node.add_child(mi)
				node._set_look(mi, {"age_days": 40})
				h7 = mesh.get_aabb().end.y
				_person(at + Vector3(2.15, 0, 1.7))
			# Stand-ins for each set (owner, 2026-11-28): the palace 1.6x and a god's statue 2.5x its city house.
			var lx := 40.5 + row * 2.3 if side else 2.0 + row * 9.0  # in the game's view behind the streets
			var lz := 40.0 if side else 27.0
			_landmark(Vector3(lx, 0.2, lz), Vector3(2.0 if side else 4.0, h7 * 1.62, 4), Color(0.86, 0.84, 0.80))
			_landmark(Vector3(lx + (5.0 if side else 5.0), 0.2, lz + 1), Vector3(1.2, h7 * 2.5, 1.2), Color(0.72, 0.55, 0.30))
		if zoom == 0.0:
			if side:
				node.cam.size = 25.0
				node.cam.keep_aspect = Camera3D.KEEP_HEIGHT
				node.cam.look_at_from_position(Vector3(25.5, 11.0, 90), Vector3(25.5, 11.0, 40))
				node.cam.near = 1.0
				node.cam.far = 200.0
			else:
				node.cam_target = Vector3(13, 0, 37)
				node.cam.size = 26.0
				node._place_camera()
	elif build_view == 90:  # the water bearer (docs/STYL-BUDOWLI.md ch. 87): eight points of his walk in a row
		# going east, then the four headings, by a fountain and a house for the scale
		node.ui.visible = false
		var wm: String = node.PEOPLE_WALKERS["water_bearer"]
		for i in 12:
			var pm := MeshInstance3D.new()
			pm.mesh = node._model(wm)
			pm.material_override = node._model_material(wm)
			var dir: int = 1 if i < 8 else i - 8
			var b := Basis(Vector3.UP, node.boat_heading(dir))
			var spot := Vector3(2.0 + i * 1.1, 0, 36.5) if i < 8 else Vector3(4.0 + (i - 8) * 1.6, 0, 38.5)
			pm.transform = Transform3D(b, spot - b * Vector3(node.WALKER_MIDDLE, 0, node.WALKER_MIDDLE))
			pm.set_instance_shader_parameter("build", 1.0)
			pm.set_instance_shader_parameter("working", 1.0)
			pm.set_instance_shader_parameter("loop_at", node.WALKER_CYCLE[wm] * (i % 8) / 8.0 if i < 8 else 0.25)
			node.add_child(pm)
		for k in 2:  # a fountain and a house behind them
			var fm := MeshInstance3D.new()
			var fname: String = ["fountain", "common_housing_3"][k]
			fm.mesh = node._model(fname)
			fm.material_override = node._model_material(fname) if k == 0 else node._building_material()
			fm.position = Vector3(2.0 + k * 3.0, 0, 33.0)
			node.add_child(fm)
			node._set_look(fm, {"age_days": 40, "workers": 100, "type": fname})
		if zoom == 0.0:
			node.cam_target = Vector3(6.5, 0, 36.0)
			node.cam.size = 9.0
			node._place_camera()
	elif build_view == 91:  # the water bearer's trial on the Quaternius body (bo_people.water_bearer_q): the row in
		# front the trial, the row behind the current one, the same eight points of the walk
		node.ui.visible = false
		for i in 16:
			var wm: String = "walker_water_bearer_q" if i < 8 else "walker_water_bearer"
			var pm := MeshInstance3D.new()
			pm.mesh = node._model(wm)
			pm.material_override = node._model_material(wm)
			var b := Basis(Vector3.UP, node.boat_heading(1))
			var spot := Vector3(2.0 + (i % 8) * 1.1, 0, 38.0 if i < 8 else 36.0)
			pm.transform = Transform3D(b, spot - b * Vector3(node.WALKER_MIDDLE, 0, node.WALKER_MIDDLE))
			pm.set_instance_shader_parameter("build", 1.0)
			pm.set_instance_shader_parameter("working", 1.0)
			pm.set_instance_shader_parameter("loop_at", node.WALKER_CYCLE[wm] * (i % 8) / 8.0)
			node.add_child(pm)
		var fm := MeshInstance3D.new()
		fm.mesh = node._model("fountain")
		fm.material_override = node._model_material("fountain")
		fm.position = Vector3(2.0, 0, 33.0)
		node.add_child(fm)
		node._set_look(fm, {"age_days": 40, "workers": 100, "type": "fountain"})
		if zoom == 0.0:
			node.cam_target = Vector3(6.5, 0, 36.5)
			node.cam.size = 7.0
			node._place_camera()
	elif build_view == 1:
		node.ui._show_tab("husbandry")
	else:
		node.ui._show_tab("population")
		node.ui._select("common_housing")
		node.ui.begin_drag(Vector2i(30, 30))
		node.ui.drag_to(Vector2i(39, 33))

# A person for scale in the comparisons: 1.75 m (0.875 tiles), a capsule in a cloak's red.
func _person(at: Vector3) -> void:
	var mi := MeshInstance3D.new()
	var cap := CapsuleMesh.new()
	cap.radius = 0.12
	cap.height = 0.875
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.75, 0.2, 0.15)
	cap.material = mat
	mi.mesh = cap
	mi.position = at + Vector3(0, 0.4375, 0)
	node.add_child(mi)

# A stand-in for a building still unmodelled: a plain block of its height.
func _landmark(corner: Vector3, size: Vector3, colour: Color) -> void:
	var mi := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_color = colour
	box.material = mat
	mi.mesh = box
	mi.position = corner + size / 2.0
	node.add_child(mi)
