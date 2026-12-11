# Headless test of the player interface (E7, E8): right panel, building column, ghost, confirm, dragging as a
# rectangle (houses, demolish) or a line (roads, walls), instant building, card.
# Run: godot --headless --path game --script res://tests/test_ui.gd
extends "res://tests/check.gd"

var game: Node3D
var frame := 0

func _init() -> void:
	game = (load("res://scenes/boot.tscn") as PackedScene).instantiate()
	game.use_save = false  # never the player's save
	root.add_child(game)

# A ruin at rest: `collapse` at its default (-1, which Godot then reports as unset) or below 0.
func at_rest(mi: MeshInstance3D) -> bool:
	var c = mi.get_instance_shader_parameter("collapse")
	return c == null or c < 0.0

func building(x: int, y: int) -> int:
	return game.sim.get_tile(x, y)["building"]

func _process(_d: float) -> bool:
	frame += 1
	if frame < 2:
		return false
	var ui = game.ui
	game.ticks_per_second = 0.0
	check(Engine.max_fps == game.MAX_FPS, "the game caps the frame rate at 60 (07-TECHNOLOGIA.md)")
	ui.instant = false
	check(ui.buildings_by_tab["hygiene_safety"].has("fountain"), "fountain in its tab")
	check(not ui.buildings_by_tab["mythology"].has("sanctuary"), "no generic sanctuary")
	for tab in ui.TABS:
		check(not ui.buildings_by_tab[tab].is_empty(), "tab %s has buildings (the column scrolls when long: test_layout.gd)" % tab)

	# One building: tab, building, tap, ghost, confirm.
	ui._show_tab("hygiene_safety")
	check(ui.flyout.visible, "the column slides out")
	ui._select("fountain")
	check(not ui.flyout.visible, "the column closes on a choice")
	check(ui.confirm_btn.disabled, "nothing to confirm yet")
	ui.tap(Vector2i(60, 38))
	check(game.ghost.get_child_count() == 4 and not ui.confirm_btn.disabled, "a 2x2 ghost and Confirm")
	ui._confirm()
	game.sim.step(1)
	check(building(60, 38) != 0, "the fountain was built")

	# Demolishing clears the other choice.
	ui._set_mode("demolish")
	check(ui.selected == "" and not ui.flyout.visible, "demolish deselects")
	ui.begin_drag(Vector2i(60, 38))
	ui.drag_to(Vector2i(61, 39))
	ui._confirm()
	game.sim.step(1)
	check(building(60, 38) == 0, "the area was demolished")

	# Roads as a line.
	ui._show_tab("general")
	ui._select("road")
	ui.begin_drag(Vector2i(56, 40))
	ui.drag_to(Vector2i(60, 42))
	check(ui._line_tiles().size() == 7, "an L of 7 tiles")
	ui.end_drag()
	ui._confirm()
	game.sim.step(1)
	check(game.sim.get_tile(60, 42)["road"], "the road was built")

	# Houses as a rectangle of 2x2 plots: an 8x2 strip over the new road (x 56-60); the fourth plot has no road.
	ui._show_tab("population")
	ui._select("common_housing")
	ui.begin_drag(Vector2i(56, 38))
	ui.drag_to(Vector2i(63, 39))
	check(ui.preview.size() == 3, "three plots by the road: %d" % ui.preview.size())
	ui._confirm()
	game.sim.step(1)
	check(building(56, 38) != 0 and building(60, 38) != 0 and building(62, 38) == 0, "the plots were built")

	# Build at once: the drag builds when the finger lifts.
	ui.instant = true
	ui._show_tab("general")
	ui._select("road")
	ui.begin_drag(Vector2i(56, 44))
	ui.drag_to(Vector2i(59, 44))
	ui.end_drag()
	game.sim.step(1)
	check(game.sim.get_tile(59, 44)["road"], "instant road")
	ui.instant = false

	# Cancel clears everything; a tap with no mode opens the card.
	ui.cancel()
	check(ui.mode == "" and ui.mode_group.get_pressed_button() == null, "cancel")
	ui.tap(Vector2i(55, 14))
	check(ui.card.visible and ui.card_text.text != "", "the card of the Palace")
	check(not ui.pray_btn.visible, "no prayer on the card of a Palace")
	check(game.screen_to_tile(Vector2(500, 360)).x >= 0, "screen to tile")
	# City report: goals of the episode, requests with a Send button that needs the goods in storage.
	ui.toggle_report()
	check(ui.report.visible, "the report opens")
	var sc: Dictionary = game.sim.get_scenario()
	check(sc["goals"].size() == 11, "eleven goals in the demo")
	check(ui._goal_text(sc["goals"][0]).length() > 0, "a goal line")
	for d in 16 * 5 + 1:  # Corinth asks for fleece in month 6; the autopilot builds on meanwhile
		game.sim.apply_build_order()
		game.sim.run_days(1)
	ui.refresh_report()
	check(game.sim.get_scenario()["requests"].size() == 1, "the request of Corinth is open")
	# The carding sheds of the FLEECE stage (day 48) shear their first fleece about half a year later.
	for d in 200:
		if ui.city_stock("fleece") >= 2:
			break
		game.sim.apply_build_order()
		game.sim.run_days(1)
	ui.refresh_report()
	check(ui.city_stock("fleece") >= 2, "fleece in storage for Corinth: %d" % ui.city_stock("fleece"))
	check(game.sim.get_scenario()["requests"].size() == 1, "the request is still open (overdue at most)")
	ui.send_request(0)
	game.sim.step(1)
	check(game.sim.get_scenario()["requests"].size() == 0, "one tap sent the fleece")
	ui._toggle_stockpile("fleece")  # Z:80: the report's switch keeps a good from use
	game.sim.step(1)
	check(game.sim.get_stockpiled().has("fleece"), "fleece stockpiled from the report")
	ui._toggle_stockpile("fleece")
	game.sim.step(1)
	check(not game.sim.get_stockpiled().has("fleece"), "and released")

	# Army and world panels (Z:135-178): the autopilot builds on until there are companies.
	for d in 400:
		if game.sim.get_companies().size() > 0:
			break
		game.sim.apply_build_order()
		game.sim.run_days(1)
	check(game.sim.get_companies().size() > 0, "companies formed in the demo")
	# Building models (docs/ASSETY.md "Parametry budynku"): a model in place of the box, its look from the core.
	game._handle_events(game.sim.drain_events())
	game._update_looks()
	var modelled := 0
	var looks_ok := true
	for b in game.sim.get_buildings():
		var node: Node3D = game.building_nodes.get(b["id"])
		if node == null or not node.has_meta("model"):
			continue
		modelled += 1
		var mi: MeshInstance3D = node.get_node("Model")
		var phase: float = mi.get_instance_shader_parameter("build")  # going up: the exact share; else done
		var phase_ok: bool = phase >= 0.999 if b["age_days"] >= game.BUILD_VISUAL_DAYS else (phase > 0.0 and phase <= 1.0)
		if b.has("sanctuary_loads_total"):  # a sanctuary goes up with its loads (sanctuary_build), not its age
			phase_ok = absf(phase - game.sanctuary_build(b)) < 0.001
		looks_ok = looks_ok and phase_ok \
			and node.get_meta("model") == game._model_name(b["type"], b.get("house_level", 0), b["id"], b.get("bull", false), b)
	check(modelled > 20 and looks_ok, "modelled buildings follow their age and level: %d" % modelled)
	var mon_seen := 0  # the demo's commemorative monuments, their model by what they were earned for (save v52)
	var mon_ok := true
	for b in game.sim.get_buildings():
		if b["type"] == "commemorative_monument" and game.building_nodes.has(b["id"]):
			mon_seen += 1
			mon_ok = mon_ok and String(b["monument"]) != "" and String(game.building_nodes[b["id"]].get_meta("model", "")) \
				== "commemorative_monument_" + game.MONUMENT_STORY[String(b["monument"])]
	print("demo commemorative monuments: %d" % mon_seen)
	for b in game.sim.get_buildings():  # the demo's Hero's Halls: the statue of the hero living there (ch. 77)
		if b["type"] == "heros_hall" and game.building_nodes.has(b["id"]):
			print("demo hero's hall %d: hero '%s', model %s" % [b["id"], b["hero"], game.building_nodes[b["id"]].get_meta("model", "")])
			check(b.has("hero") and String(game.building_nodes[b["id"]].get_meta("model", "")) == game.heros_hall_model(String(b["hero"])),
				"a Hero's Hall shows the hero living in it")
	check(mon_ok, "the demo's monuments show what they were earned for")
	# Houses tell their family's story (R-018): the id picks it, the same at every level; the three stories,
	# the four turns and several sizes all occur; a turned and scaled house stays on its plot.
	var stories := {}
	var turns := {}
	var on_plot := true
	var doors_ok := true
	for b in game.sim.get_buildings():
		if b["type"] != "common_housing":
			continue
		stories[game.house_story(b["id"])] = true
		var node: Node3D = game.building_nodes.get(b["id"])
		if node != null and node.has_node("Model"):
			var mi: MeshInstance3D = node.get_node("Model")
			var turn: int = mi.get_meta("turn", -1)
			turns[turn] = true
			# The door looks at a road: the turn is one of those facing the nearest road (and the basis agrees).
			var allowed: Array = game.door_turns(b["x"], b["y"], 2, 2)
			var door: Vector3 = mi.transform.basis * Vector3(0, 0, 1)
			var want: Vector3 = [Vector3(0, 0, 1), Vector3(1, 0, 0), Vector3(0, 0, -1), Vector3(-1, 0, 0)][turn]
			doors_ok = doors_ok and turn in allowed and door.normalized().distance_to(want) < 0.01
			var box: AABB = mi.transform * mi.mesh.get_aabb()
			on_plot = on_plot and box.position.x >= b["x"] - 0.01 and box.position.z >= b["y"] - 0.01 \
				and box.end.x <= b["x"] + 2.01 and box.end.z <= b["y"] + 2.01
	var keeps := true
	for level in range(1, 8):
		var name: String = game._model_name("common_housing", level, 7)
		keeps = keeps and (not name.ends_with("_shepherds") and not name.ends_with("_gardeners") and not name.ends_with("_potters") \
			or name.ends_with("_" + game.house_story(7)))
	check(stories.size() == 3 and turns.size() >= 2 and on_plot and keeps and doors_ok,
		"houses: %d stories, %d turns, doors to the road %s, on their plots %s, a story kept through the levels %s" \
			% [stories.size(), turns.size(), doors_ok, on_plot, keeps])
	# A house that falls (risks.cpp ruin_building: the ruins' building_placed comes before the house's removal):
	# the ruin of its level in its place and turn, falling, then at rest; ruins with no house before them at rest.
	var fell := false
	for b in game.sim.get_buildings():
		var node: Node3D = game.building_nodes.get(b["id"])
		if b["type"] != "common_housing" or node == null or not node.has_node("Model"):
			continue
		var house: MeshInstance3D = node.get_node("Model")
		game._handle_events([{"type": "building_placed", "id": 990001, "building_type": "ruins", "x": b["x"], "y": b["y"],
			"width": 2, "height": 2, "parent": 0}])
		var ruin: Node3D = game.building_nodes.get(990001)
		var level := int(String(node.get_meta("model")).split("_")[2])
		var rmi: MeshInstance3D = ruin.get_node_or_null("Ruin") if ruin != null else null
		var own := String(node.get_meta("model")) + "_ruin"
		var want := own if game._model(own) != null else "common_housing_%d_ruin" % level
		var falling_ok: bool = rmi != null and ruin.get_meta("ruin") == want \
			and rmi.transform.is_equal_approx(house.transform) and game.falling.has(990001) \
			and (rmi.material_override as ShaderMaterial).get_shader_parameter("ruin_len") > 1 \
			and rmi.get_instance_shader_parameter("collapse") == 0.0
		var dust: CPUParticles3D = ruin.get_node_or_null("Dust") if ruin != null else null
		var dust_ok: bool = dust != null and dust.emitting and dust.one_shot \
			and absf(dust.position.x - (b["x"] + 1.0)) < 0.01 and absf(dust.position.z - (b["y"] + 1.0)) < 0.01
		game._run_falls(game.RUIN_FALL + 0.1)
		var rests: bool = rmi != null and at_rest(rmi) and not game.falling.has(990001)
		game.building_nodes.erase(990001)
		ruin.free()
		game._handle_events([{"type": "building_placed", "id": 990002, "building_type": "ruins", "x": 1, "y": 1,
			"width": 2, "height": 2, "parent": 0}])
		var old: Node3D = game.building_nodes.get(990002)
		var still: bool = old != null and old.has_node("Ruin") and not game.falling.has(990002) and not old.has_node("Dust") \
			and at_rest(old.get_node("Ruin"))
		game.building_nodes.erase(990002)
		old.free()
		check(falling_ok and rests and still and dust_ok,
			"a fallen house: its ruin in its place %s, at rest after the fall %s, an old ruin at rest, no dust %s, the fall's dust %s" \
			% [falling_ok, rests, still, dust_ok])
		fell = true
		break
	check(fell, "a modelled house to fall")
	# A granary's 8 bins (doc 19: 8 slots x 4 loads; a fixed order, 2026-11-28): each food in as many slots as its
	# loads need, the last one part full, in the order of data/goods.json; what does not fit is not shown.
	var unpack := func(v: Vector4) -> Array:
		var out := []
		for slot in 8:
			var code: int = (int(v[slot / 2]) >> (8 * (slot % 2))) & 255
			out.append([code / 5 - 1, code % 5])
		return out
	var bins: Array = unpack.call(game.store_slots({"fish": 8, "wheat": 6, "cheese": 3}))
	var bins_ok: bool = bins == [[0, 4], [0, 2], [3, 3], [4, 4], [4, 4], [-1, 0], [-1, 0], [-1, 0]]
	var full: Array = unpack.call(game.store_slots({"wheat": 32, "oranges": 4}))
	bins_ok = bins_ok and full.all(func(x): return x == [0, 4])
	bins_ok = bins_ok and unpack.call(game.store_slots({})).all(func(x): return x == [-1, 0])
	check(bins_ok, "a granary's bins: foods in their order, 4 loads a bin, part full last, overflow hidden: %s" % [bins])
	# A storehouse's bays: its goods in their order (data/goods.json), a sculpture a bay to itself (doc 19).
	var bays: Array = unpack.call(game.store_slots({"wood": 5, "sculpture": 2, "wheat": 1}, game.STOREHOUSE_ORDER))
	var wood: int = game.STORE_GOODS.find("wood")
	var sculpt: int = game.STORE_GOODS.find("sculpture")
	check(bays == [[0, 1], [wood, 4], [wood, 1], [sculpt, 1], [sculpt, 1], [-1, 0], [-1, 0], [-1, 0]],
		"a storehouse's bays: goods in their order, a sculpture a bay: %s" % [bays])
	# A granary that falls gets its own ruin (R-018 point 10).
	var granary_seen := false
	for b in game.sim.get_buildings():
		var gnode: Node3D = game.building_nodes.get(b["id"])
		if b["type"] != "granary" or gnode == null or not gnode.has_node("Model"):
			continue
		game._handle_events([{"type": "building_placed", "id": 990003, "building_type": "ruins", "x": b["x"], "y": b["y"],
			"width": 4, "height": 4, "parent": 0}])
		var gr: Node3D = game.building_nodes.get(990003)
		var gmodel := String(gnode.get_meta("model"))
		check(gmodel == "granary_" + game.building_story("granary", b["id"]),
			"a granary's story from its id: %s" % gmodel)
		check(gr != null and gr.get_meta("ruin", "") == gmodel + "_ruin" and gr.has_node("Dust"),
			"a fallen granary: its own story's ruin and dust")
		game.building_nodes.erase(990003)
		if gr != null:
			gr.free()
		granary_seen = true
		break
	check(granary_seen, "a modelled granary in the demo to fall")
	# A work loop (R-020): the crane granary has its own material playing its loop; a plain one shares the common.
	var crane_mat: ShaderMaterial = game._model_material("granary_crane")
	check(crane_mat != game._building_material() and crane_mat.get_shader_parameter("loop_len") == 240,
		"the crane granary's work loop: 240 frames (10 s)")
	check(game._model_material("granary_stone") == game._building_material(), "no loop, the common material")
	var gstories := {}
	for id in 30:
		gstories[game.building_story("granary", id)] = true
	check(gstories.size() == 3, "the three granary stories all occur")
	var fstories := {}  # the fountain's stories (tools/blender/bo_fountain.py): bowls, dolphin, amphora
	for id in 30:
		var fname: String = game._model_name("fountain", 0, id)
		fstories[fname] = true
		check(game._model(fname) != null and game._model(fname + "_lod1") != null and game._model(fname + "_ruin") != null,
			"fountain model, far view and ruin: " + fname)
	check(fstories.size() == 3, "the three fountain stories all occur")
	var sstories := {}  # the storehouse's stories: timber, stone, crane (its work loop, R-020)
	for id in 30:
		var sname: String = game._model_name("storehouse", 0, id)
		sstories[sname] = true
		check(game._model(sname) != null and game._model(sname + "_lod1") != null and game._model(sname + "_ruin") != null,
			"storehouse model, far view and ruin: " + sname)
	check(sstories.size() == 3, "the three storehouse stories all occur")
	check(game._model_material("storehouse_crane") != game._building_material(), "the crane storehouse has its work loop")
	# Slopes in the picture (L-099): a ramp rises a level over its tile, a half slope's halves half a level each.
	var rs: Dictionary = game.tile_slope(2)
	var hl: Dictionary = game.tile_slope(6)
	var hu: Dictionary = game.tile_slope(10)
	check(game.tile_slope(0)["rise"] == Vector2.ZERO and rs["rise"] == Vector2(0.5, 0) and rs["lift"] == 0.25
		and hl["rise"] == Vector2(0.25, 0) and hl["lift"] == 0.125 and hu["lift"] == 0.375, "slopes: ramp and half slope")
	# The road's look follows the appeal (Z:156; S-008: paved above 3), presentation only.
	check(game.road_look(true, false, 4) == 2.0 and game.road_look(true, false, 3) == 1.0
		and game.road_look(true, true, 20) == 0.0 and game.road_look(false, false, 20) == 0.0, "road look thresholds")
	game._update_roads()
	var roads_ok: bool = not game.road_tiles.is_empty()
	var paved := 0
	var mw: int = game.sim.get_map_width()
	for i in game.road_tiles:
		var tile: Dictionary = game.sim.get_tile(i % mw, i / mw)
		var want: float = game.road_look(tile["road"], tile["roadblock"], game.sim.get_appeal(i % mw, i / mw))
		roads_ok = roads_ok and game.road_shown.get(i, -1.0) == want
		paved += 1 if want == 2.0 else 0
	check(roads_ok, "every road tile shows its look by the appeal (%d paved of %d)" % [paved, game.road_tiles.size()])
	# Farms (docs/STYL-BUDOWLI.md ch. 19): every model and far view; the plots sown by the staff, the stage by the
	# growth; every farm in the demo shows its own.
	for kind in ["wheat_farm", "carrot_farm", "onion_farm"]:
		for story in game.FARM_STORIES:
			check(game._model(kind + "_" + story) != null and game._model(kind + "_" + story + "_lod1") != null
				and game._model(kind + "_" + story + "_ruin") != null,
				"farm model, far view and ruin: %s_%s" % [kind, story])
		# The old farm's well sweep works in a loop (R-020, bo_farm.well_sweep): 12 s at 24 frames.
		var sweep: ShaderMaterial = game._model_material(kind + "_old")
		check(sweep != game._building_material() and sweep.get_shader_parameter("loop_len") == 288,
			"the old farm's well sweep: its work loop, 288 frames (12 s): " + kind)
		check(game._model_material(kind + "_young") == game._building_material(), "a young farm: no loop")
	var farm_full: Vector4 = game.farm_slots(1.0, 100)
	var farm_half: Vector4 = game.farm_slots(0.4, 50)
	var farm_none: Vector4 = game.farm_slots(0.0, 0)
	check(int(farm_full.x) == (31 | 31 << 8) and int(farm_full.y) == (31 | 31 << 8) and int(farm_full.z) == 31, "a ripe, fully staffed farm")
	check(int(farm_half.x) == (16 | 16 << 8) and int(farm_half.y) == (16 | 36 << 8) and int(farm_half.z) == 36,
		"half staffed: three plots sown at stage 2, two fallow")
	check(int(farm_none.x) == (6 | 36 << 8) and int(farm_none.z) == 36, "no staff: one plot just tilled, the rest fallow")
	var farms := 0
	var farms_ok := true
	for b in game.sim.get_buildings():
		if not b.has("growth"):
			continue
		var node: Node3D = game.building_nodes.get(b["id"])
		if node == null or not node.has_node("Model"):
			continue
		farms += 1
		var fm: MeshInstance3D = node.get_node("Model")
		farms_ok = farms_ok and fm.get_instance_shader_parameter("store") == game.farm_slots(b["growth"], b.get("staffing", 0))
	check(farms > 0 and farms_ok, "every farm shows its plots by its growth and staff (%d)" % farms)
	# A farm that falls (Z: farms carry damage and fire risks, data/building_stats.json) gets its own ruin.
	var farm_fell := false
	for b in game.sim.get_buildings():
		var fnode: Node3D = game.building_nodes.get(b["id"])
		if not b.has("growth") or fnode == null or not fnode.has_node("Model"):
			continue
		game._handle_events([{"type": "building_placed", "id": 990004, "building_type": "ruins", "x": b["x"], "y": b["y"],
			"width": 3, "height": 3, "parent": 0}])
		var fr: Node3D = game.building_nodes.get(990004)
		check(fr != null and fr.get_meta("ruin", "") == String(fnode.get_meta("model")) + "_ruin" and fr.has_node("Dust"),
			"a fallen farm: its own story's ruin and dust (%s)" % fnode.get_meta("model"))
		game.building_nodes.erase(990004)
		if fr != null:
			fr.free()
		farm_fell = true
		break
	check(farm_fell, "a modelled farm in the demo to fall")
	# An agora that burns (its fire risk, data/building_stats.json) gets its own ruin, and each of its stalls (gone
	# with it, city.cpp remove_building) its own ruin in its place under the agora's.
	var agora_fell := false
	for b in game.sim.get_buildings():
		var anode: Node3D = game.building_nodes.get(b["id"])
		if not b["type"] in game.AGORAS or anode == null or not anode.has_node("Model"):
			continue
		var stalls := 0
		for id in game.building_nodes:
			var sp: Dictionary = game.building_nodes[id].get_meta("placed", {})
			if game.STALL_STORIES.has(sp.get("building_type", "")) and game.building_nodes[id].has_node("Model") \
					and int(sp.get("parent", 0)) == b["id"]:
				stalls += 1
		game._handle_events([{"type": "building_placed", "id": 990005, "building_type": "ruins", "x": b["x"], "y": b["y"],
			"width": b["width"], "height": b["height"], "parent": 0}])
		var ar: Node3D = game.building_nodes.get(990005)
		var stall_ruins := 0
		if ar != null:
			for c in ar.get_children():
				if String(c.name).begins_with("RuinStall"):
					stall_ruins += 1
		check(ar != null and ar.get_meta("ruin", "") == String(anode.get_meta("model")) + "_ruin" and stalls > 0
			and stall_ruins == stalls, "a fallen agora: its own ruin and its %d stalls' ruins (%d)" % [stalls, stall_ruins])
		game._run_falls(0.5)
		var mid = null
		for c in ar.get_children():
			if String(c.name).begins_with("RuinStall"):
				mid = (c as MeshInstance3D).get_instance_shader_parameter("collapse")
				break
		check(mid != null and absf(float(mid) - 0.5) < 0.01, "the stalls' ruins fall with the agora's: %s" % [mid])
		game.falling.erase(990005)
		game.building_nodes.erase(990005)
		ar.free()
		agora_fell = true
		break
	check(agora_fell, "a modelled agora in the demo to fall")
	# A roadblock taken by the gods' earthquake (wrath.cpp: its road turns to rock) falls in its place: its ruin, its
	# dust, falling, then at rest; cleared when a road is laid there again.
	var rb_i: int = game.roadblock_nodes.keys()[0] if not game.roadblock_nodes.is_empty() else -1
	if rb_i >= 0:
		var rb: MeshInstance3D = game.roadblock_nodes[rb_i]
		game._fall_roadblock(rb_i, rb)
		var rr: MeshInstance3D = game.roadblock_ruins.get(rb_i)
		check(rr != null and String(rr.get_meta("model")) == String(rb.get_meta("model")) + "_ruin" and rr.has_node("Dust")
			and rr.transform == rb.transform, "a fallen roadblock: its own story's ruin, in its place and turn, with dust")
		game._run_falls(game.RUIN_FALL + 0.1)
		check(rr != null and rr.get_instance_shader_parameter("collapse") == -1.0, "the roadblock's ruin at rest after its fall")
		game._update_roadblocks()  # its tile is still a road in the demo: the rubble goes
		check(not game.roadblock_ruins.has(rb_i), "a road laid again clears the roadblock's rubble")
	check(rb_i >= 0, "a roadblock in the demo to fall")
	# The works office (docs/STYL-BUDOWLI.md ch. 21): each story's model, far view, ruin and work loop (the grindstone,
	# 3 s at 24 frames); in the demo each office takes its story's model and turns its door to its road.
	for story in game.BUILDING_STORIES["maintenance_office"]:
		var wname: String = "maintenance_office_" + story
		check(game._model(wname) != null and game._model(wname + "_lod1") != null and game._model(wname + "_ruin") != null,
			"works office model, far view and ruin: " + wname)
		var wmat: ShaderMaterial = game._model_material(wname)
		check(wmat != game._building_material() and wmat.get_shader_parameter("loop_len") == 72,
			"the works office's grindstone turns in a loop of 72 frames (3 s): " + wname)
	var offices := 0
	var offices_ok := true
	for b in game.sim.get_buildings():
		if b["type"] != "maintenance_office":
			continue
		var onode: Node3D = game.building_nodes.get(b["id"])
		if onode == null or not onode.has_node("Model"):
			offices_ok = false
			continue
		offices += 1
		var om: MeshInstance3D = onode.get_node("Model")
		var road_turns: Array = game.door_turns(b["x"], b["y"], b["width"], b["height"])
		offices_ok = offices_ok and String(onode.get_meta("model")) == "maintenance_office_" + game.building_story("maintenance_office", b["id"]) \
			and int(om.get_meta("turn")) in road_turns
	check(offices > 0 and offices_ok, "every works office in the demo: its story's model, its door to its road (%d)" % offices)
	# The watch post (docs/STYL-BUDOWLI.md ch. 22): each story's model, far view, ruin and work loop (the pennant,
	# 2.25 s at 24 frames); in the demo each post takes its story's model and turns its door to its road.
	for story in game.BUILDING_STORIES["watchpost"]:
		var pname: String = "watchpost_" + story
		check(game._model(pname) != null and game._model(pname + "_lod1") != null and game._model(pname + "_ruin") != null,
			"watch post model, far view and ruin: " + pname)
		var pmat: ShaderMaterial = game._model_material(pname)
		check(pmat != game._building_material() and pmat.get_shader_parameter("loop_len") == 54,
			"the watch post's pennant flies in a loop of 54 frames (2.25 s): " + pname)
	var posts := 0
	var posts_ok := true
	for b in game.sim.get_buildings():
		if b["type"] != "watchpost":
			continue
		var pnode: Node3D = game.building_nodes.get(b["id"])
		if pnode == null or not pnode.has_node("Model"):
			posts_ok = false
			continue
		posts += 1
		var pm: MeshInstance3D = pnode.get_node("Model")
		var post_turns: Array = game.door_turns(b["x"], b["y"], b["width"], b["height"])
		posts_ok = posts_ok and String(pnode.get_meta("model")) == "watchpost_" + game.building_story("watchpost", b["id"]) \
			and int(pm.get_meta("turn")) in post_turns
	check(posts > 0 and posts_ok, "every watch post in the demo: its story's model, its door to its road (%d)" % posts)
	# The infirmary (docs/STYL-BUDOWLI.md ch. 23): each story's model, far view, ruin and work loop (the paddle in
	# the cauldron, 4 s at 24 frames); the model each id takes, the gate to the road.
	for story in game.BUILDING_STORIES["infirmary"]:
		var iname: String = "infirmary_" + story
		check(game._model(iname) != null and game._model(iname + "_lod1") != null and game._model(iname + "_ruin") != null,
			"infirmary model, far view and ruin: " + iname)
		var imat: ShaderMaterial = game._model_material(iname)
		check(imat != game._building_material() and imat.get_shader_parameter("loop_len") == 96,
			"the infirmary's paddle stirs in a loop of 96 frames (4 s): " + iname)
	# The test's moment is the demo's day 159, a day before its first infirmary (day 160): the model each id takes
	# and the gate turned to the road, as for the works office and the watch post above.
	var inf_ok: bool = "infirmary" in game.DOOR_TO_ROAD
	for id in range(6):
		inf_ok = inf_ok and game._model_name("infirmary", 0, id) == "infirmary_" + game.building_story("infirmary", id)
	check(inf_ok, "an infirmary takes its story's model by its id and turns its gate to its road")
	# The boar hunters' lodge (docs/STYL-BUDOWLI.md ch. 24): each story's model, far view, ruin and work loop (the
	# cleaver and the boar, 3 s at 24 frames); the model each id takes, the door to the road.
	for story in game.BUILDING_STORIES["boar_hunters_lodge"]:
		var hname: String = "boar_hunters_lodge_" + story
		check(game._model(hname) != null and game._model(hname + "_lod1") != null and game._model(hname + "_ruin") != null,
			"hunters' lodge model, far view and ruin: " + hname)
		var hmat: ShaderMaterial = game._model_material(hname)
		check(hmat != game._building_material() and hmat.get_shader_parameter("loop_len") == 72,
			"the hunters' lodge's cleaver chops in a loop of 72 frames (3 s): " + hname)
	var lodge_ok: bool = "boar_hunters_lodge" in game.DOOR_TO_ROAD
	for id in range(6):
		lodge_ok = lodge_ok and game._model_name("boar_hunters_lodge", 0, id) == "boar_hunters_lodge_" + game.building_story("boar_hunters_lodge", id)
	check(lodge_ok, "a hunters' lodge takes its story's model by its id and turns its door to its road")
	# Its meat cart (ch. 24): slot 0 holds the lodge's finished loads of pork, (pork + 1) x 5 + loads, 4 at most.
	var cart: Vector4 = game.store_slots({"pork": 3}, ["pork"])
	check(int(cart.x) == (game.STORE_GOODS.find("pork") + 1) * 5 + 3 and cart.y == 0.0,
		"the hunters' lodge's cart shows its 3 waiting loads of pork (%s)" % str(cart))
	# The expansion's hunting lodge (ch. 24, prey "deer"): models, its loop as the boars' lodge's, the model by id,
	# its door to the road; its cart's rows: venison in slot 0, pork in slot 1, from the lodge's units.
	for story in game.BUILDING_STORIES["hunting_lodge"]:
		var dname: String = "hunting_lodge_" + story
		check(game._model(dname) != null and game._model(dname + "_lod1") != null and game._model(dname + "_ruin") != null,
			"hunting lodge model, far view and ruin: " + dname)
		check(game._model_material(dname).get_shader_parameter("loop_len") == 72, "the hunting lodge's loop: " + dname)
	var deer_ok: bool = "hunting_lodge" in game.DOOR_TO_ROAD
	for id in range(6):
		deer_ok = deer_ok and game._model_name("hunting_lodge", 0, id) == "hunting_lodge_" + game.building_story("hunting_lodge", id)
	check(deer_ok, "a hunting lodge takes its story's model by its id and turns its door to its road")
	var rows: Vector4 = game.lodge_slots({"meat": 250, "pork": 700})
	var meat_code: int = (game.STORE_GOODS.find("meat") + 1) * 5
	var pork_code: int = (game.STORE_GOODS.find("pork") + 1) * 5
	check(int(rows.x) == (meat_code + 2) | ((pork_code + 4) << 8), "the hunting lodge's cart: 2 loads of venison, 4 (of 7) of pork (%s)" % str(rows))
	check(int(game.lodge_slots({"pork": 100}).x) == (pork_code + 1) << 8, "the hunting lodge's cart: pork in its own row without venison")
	# The fishery (docs/STYL-BUDOWLI.md ch. 25): each story's model, far view, ruin and work loop (the net, 4 s);
	# in the demo each fishery takes its story's model and turns its north to the water side the core found; its
	# states: the boat on the stocks, moored (with the fish of a waiting load), out.
	for story in game.BUILDING_STORIES["fishery"]:
		var fname: String = "fishery_" + story
		check(game._model(fname) != null and game._model(fname + "_lod1") != null and game._model(fname + "_ruin") != null,
			"fishery model, far view and ruin: " + fname)
		check(game._model_material(fname).get_shader_parameter("loop_len") == 96, "the fishery's net sways in 96 frames: " + fname)
	var fisheries := 0
	var fish_ok := true
	for b in game.sim.get_buildings():
		if b["type"] != "fishery":
			continue
		var fnode: Node3D = game.building_nodes.get(b["id"])
		if fnode == null or not fnode.has_node("Model"):
			fish_ok = false
			continue
		fisheries += 1
		var fm: MeshInstance3D = fnode.get_node("Model")
		fish_ok = fish_ok and String(fnode.get_meta("model")) == "fishery_" + game.building_story("fishery", b["id"]) \
			and int(fm.get_meta("turn")) == game.water_turn(int(b["rotation"])) and b.has("boat") \
			and fm.get_instance_shader_parameter("store") == game.fishery_slots(int(b["boat"]), int(b["output_loads"]), float(b.get("boat_progress", 0.0)))
	check(fisheries > 0 and fish_ok, "every fishery in the demo: its story's model, its north to the water, its boat's state (%d)" % fisheries)
	var fc: int = (game.STORE_GOODS.find("fish") + 1) * 5
	check(game.fishery_slots(0, 0, 0.0) == Vector4(fc + 1, (fc + 4) << 8, 0, 0)
		and game.fishery_slots(0, 0, 0.6) == Vector4(fc + 3, (fc + 2) << 8, 0, 0)
		and game.fishery_slots(0, 0, 0.95) == Vector4(fc + 4, (fc + 1) << 8, 0, 0)
		and game.fishery_slots(1, 1, 1.0) == Vector4((fc + 1) << 8, fc + 1, 0, 0)
		and game.fishery_slots(2, 0, 1.0) == Vector4(0, 0, 0, 0),
		"the fishery's states: the boat in 4 stages with its timber used up, moored with fish, out")
	check(game.water_turn(0) == 0 and game.water_turn(1) == 3 and game.water_turn(2) == 2 and game.water_turn(3) == 1,
		"a fishery's model turns its north to the water: N, E, S, W")
	# The dairy and its goats (ch. 33): stories, far views, ruins, loops; cheese wheels, the goat's udder.
	for story in game.BUILDING_STORIES["dairy"]:
		var dname: String = "dairy_" + story
		check(game._model(dname) != null and game._model(dname + "_lod1") != null and game._model(dname + "_ruin") != null,
			"dairy model, far view and ruin: " + dname)
		check(game._model_material(dname).get_shader_parameter("loop_len") == 96, "the goat at the rack and the paddle in 96 frames: " + dname)
	check(game._model("goat") != null and game._model("goat_lod1") != null, "the goat's model and far view")
	check(game._model_material("goat").get_shader_parameter("loop_len") == 96, "the goat browses in 96 frames")
	check(game.goat_slots(0.0) == Vector4(6, 0, 0, 0) and game.goat_slots(0.9) == Vector4(11, 0, 0, 0),
		"the goat milked, its udder full")
	check("dairy" in game.DOOR_TO_ROAD, "the dairy's door looks at the road")
	# The corral and its cattle (ch. 34): stories, far views, ruins, loops; the haunches of beef; the coats, the bull.
	for story in game.BUILDING_STORIES["corral"]:
		var oname: String = "corral_" + story
		check(game._model(oname) != null and game._model(oname + "_lod1") != null and game._model(oname + "_ruin") != null,
			"corral model, far view and ruin: " + oname)
		check(game._model_material(oname).get_shader_parameter("loop_len") == 96, "the cow at the manger in 96 frames: " + oname)
	for coat in ["brown", "black", "fawn", "bull"]:
		check(game._model("cattle_" + coat) != null and game._model("cattle_" + coat + "_lod1") != null,
			"the cattle's model and far view: " + coat)
		check(game._model_material("cattle_" + coat).get_shader_parameter("loop_len") == 96, "cattle graze in 96 frames: " + coat)
	check(game._model_name("cattle", 0, 5, true) == "cattle_bull", "the corral's bull has its own model")
	check(game._model_name("cattle", 0, 5).begins_with("cattle_") and game._model_name("cattle", 0, 5) != "cattle_bull",
		"a cow's coat by its id")
	var coats_seen := {}
	for cid in 40:
		coats_seen[game._model_name("cattle", 0, cid)] = true
	check(coats_seen.size() == 3, "the cows come in three coats")
	check("corral" in game.DOOR_TO_ROAD, "the corral's door looks at the road")
	var meat_u: int = (game.STORE_GOODS.find("meat") + 1) * 5
	check(game.corral_slots(2, 0) == Vector4(meat_u + 2, 0, 0, 0), "an empty pen: no cow, no hay, the beef as crates")
	check(int(game.corral_slots(0, 2).y) == meat_u + 2 and int(game.corral_slots(5, 7).y) == meat_u + 3,
		"the pen holds the cows ready for slaughter, at most 3 (slot 2)")
	# The masonry shop (ch. 35): stories, far views, ruins, the mallet's loop; the block slab by slab, the marble.
	for story in game.BUILDING_STORIES["masonry_shop"]:
		var mname: String = "masonry_shop_" + story
		check(game._model(mname) != null and game._model(mname + "_lod1") != null and game._model(mname + "_ruin") != null,
			"masonry shop model, far view and ruin: " + mname)
		check(game._model_material(mname).get_shader_parameter("loop_len") == 96, "the mallet strikes in 96 frames: " + mname)
	var marble_u: int = (game.STORE_GOODS.find("marble") + 1) * 5
	check(game.masonry_slots(0, 0.0, true) == Vector4(marble_u + 4, 0, 0, 0), "a new block: 8 slabs, no marble waiting")
	check(game.masonry_slots(2, 64.0, true) == Vector4((marble_u + 2) << 8, 0, 0, 0),
		"four months on: 4 slabs left, 2 loads waiting")
	check(game.masonry_slots(0, 80.0, true) == Vector4(marble_u + 4, 0, 0, 0), "at 3 slabs a new block comes in")
	check(game.masonry_slots(0, 40.0, false) == Vector4(marble_u + 4, 0, 0, 0), "an idle shop shows a whole block")
	check("masonry_shop" in game.DOOR_TO_ROAD, "the masonry shop faces the road")
	# The timber mill (ch. 36): stories, far views, ruins, the saw's loop; the logs brought in, the sawn timber.
	for story in game.BUILDING_STORIES["timber_mill"]:
		var tname: String = "timber_mill_" + story
		check(game._model(tname) != null and game._model(tname + "_lod1") != null and game._model(tname + "_ruin") != null,
			"timber mill model, far view and ruin: " + tname)
		check(game._model_material(tname).get_shader_parameter("loop_len") == 96, "the saw works in 96 frames: " + tname)
	var wood_u: int = (game.STORE_GOODS.find("wood") + 1) * 5
	check(game.timber_slots({}, 0) == Vector4(0, 0, 0, 0), "a new mill: no logs, no timber waiting")
	check(game.timber_slots({"wood": 50}, 2) == Vector4((wood_u + 2) | ((wood_u + 2) << 8), 0, 0, 0),
		"two trips of logs in, two loads sawn")
	check(game.timber_slots({"wood": 75}, 6) == Vector4((wood_u + 3) | ((wood_u + 4) << 8), 0, 0, 0),
		"three trips at most, four loads at most")
	check("timber_mill" in game.DOOR_TO_ROAD, "the timber mill's door looks at the road")
	# The artisans' guild (ch. 42): stories, far views, ruins, the crane's loop.
	for story in game.BUILDING_STORIES["artisans_guild"]:
		var guname: String = "artisans_guild_" + story
		check(game._model(guname) != null and game._model(guname + "_lod1") != null and game._model(guname + "_ruin") != null,
			"artisans' guild model, far view and ruin: " + guname)
		check(game._model_material(guname).get_shader_parameter("loop_len") == 192, "the crane in 192 frames: " + guname)
	check("artisans_guild" in game.DOOR_TO_ROAD, "the artisans' guild faces the road")
	# The black marble workshop (ch. 44): stories, far views, ruins, the polishing loop; its block and polished blocks.
	for story in game.BUILDING_STORIES["black_marble_workshop"]:
		var bmname: String = "black_marble_workshop_" + story
		check(game._model(bmname) != null and game._model(bmname + "_lod1") != null and game._model(bmname + "_ruin") != null,
			"black marble workshop model, far view and ruin: " + bmname)
		check(game._model_material(bmname).get_shader_parameter("loop_len") == 144, "the polishing in 144 frames: " + bmname)
	var black_u: int = (game.STORE_GOODS.find("black_marble") + 1) * 5
	check(game.masonry_slots(0, 0.0, true, "black_marble") == Vector4(black_u + 4, 0, 0, 0),
		"a new black block: 8 slabs, nothing waiting")
	check(game.masonry_slots(3, 32.0, true, "black_marble") == Vector4((black_u + 2) | ((black_u + 3) << 8), 0, 0, 0),
		"two months in: 6 slabs left, three loads waiting")
	check("black_marble_workshop" in game.DOOR_TO_ROAD, "the black marble workshop faces the road")
	# The orichalc refinery (ch. 45): stories, far views, ruins, the stamp mill's loop; its ore and its orichalc.
	for story in game.BUILDING_STORIES["refinery"]:
		var rfname: String = "refinery_" + story
		check(game._model(rfname) != null and game._model(rfname + "_lod1") != null and game._model(rfname + "_ruin") != null,
			"refinery model, far view and ruin: " + rfname)
		check(game._model_material(rfname).get_shader_parameter("loop_len") == 96, "the stamp mill in 96 frames: " + rfname)
	var ori_u: int = (game.STORE_GOODS.find("orichalc") + 1) * 5
	check(game.extraction_slots("orichalc", {"orichalc": 50}, 3) == Vector4((ori_u + 2) | ((ori_u + 3) << 8), 0, 0, 0),
		"two trips of ore in, three loads of orichalc waiting")
	check("refinery" in game.DOOR_TO_ROAD, "the refinery faces the road")
	# The horse ranch (ch. 46): stories, far views, ruins, the drinking horse's loop; its wheat; its enclosure's place,
	# turn and horses.
	for story in game.BUILDING_STORIES["horse_ranch"]:
		var raname: String = "horse_ranch_" + story
		check(game._model(raname) != null and game._model(raname + "_lod1") != null and game._model(raname + "_ruin") != null,
			"horse ranch model, far view and ruin: " + raname)
		check(game._model_material(raname).get_shader_parameter("loop_len") == 144, "the horse drinks in 144 frames: " + raname)
	check(game._model("horse_ranch_enclosure") != null and game._model("horse_ranch_enclosure_lod1") != null,
		"the horse ranch's enclosure, near and far")
	var wheat_u: int = (game.STORE_GOODS.find("wheat") + 1) * 5
	check(game.ranch_slots({"wheat": 250}) == Vector4(wheat_u + 2, 0, 0, 0), "250 units of wheat: two sacks")
	check(game.ranch_slots({"wheat": 250}, 100) == Vector4((wheat_u + 2) | ((wheat_u + 3) << 8), 0, 0, 0),
		"a full staff: three horses raised in the yard")
	check(game.ranch_slots({}, 40) == Vector4((wheat_u + 2) << 8, 0, 0, 0), "40 % of the staff: two horses in the yard")
	check(game.ranch_slots({"wheat": 400}) == Vector4(wheat_u + 4, 0, 0, 0), "400 units, the most: four sacks")
	check(game.enclosure_slots(6) == Vector4((wheat_u + 4) | ((wheat_u + 2) << 8), 0, 0, 0), "six horses in the enclosure")
	check(game.enclosure_slots(3) == Vector4(wheat_u + 3, 0, 0, 0), "three horses in the enclosure")
	check(game.enclosure_rect(10, 10, 0) == Rect2i(14, 10, 3, 3) and game.enclosure_rect(10, 10, 1) == Rect2i(10, 14, 3, 3)
		and game.enclosure_rect(10, 10, 2) == Rect2i(7, 10, 3, 3) and game.enclosure_rect(10, 10, 3) == Rect2i(10, 7, 3, 3),
		"the enclosure beside the ranch on its rotation's side, as the core places it")
	for rot in 4:  # the gate (the model's west, -x) faces the ranch
		var gate := Basis(Vector3.UP, game.enclosure_turn(rot) * PI / 2.0) * Vector3(-1, 0, 0)
		var toward: Vector3 = [Vector3(-1, 0, 0), Vector3(0, 0, -1), Vector3(1, 0, 0), Vector3(0, 0, 1)][rot]
		check(gate.distance_to(toward) < 0.01, "the enclosure's gate faces the ranch, rotation %d" % rot)
	check("horse_ranch" in game.DOOR_TO_ROAD, "the horse ranch faces the road")
	# The chariot works (ch. 47): stories, far views, ruins, the wheel's loop; its wood, chariots and horses.
	for story in game.BUILDING_STORIES["chariot_factory"]:
		var cfname: String = "chariot_factory_" + story
		check(game._model(cfname) != null and game._model(cfname + "_lod1") != null and game._model(cfname + "_ruin") != null,
			"chariot works model, far view and ruin: " + cfname)
		check(game._model_material(cfname).get_shader_parameter("loop_len") == 96, "the wheel turns in 96 frames: " + cfname)
	var wood_cu: int = (game.STORE_GOODS.find("wood") + 1) * 5
	check(game.chariot_slots({"wood": 2, "horses": 3}, 5) == Vector4((wood_cu + 2) | ((wood_cu + 4) << 8), wood_cu + 3, 0, 0),
		"two pieces of wood, four chariots at most, three horses")
	check(game.chariot_slots({}, 0) == Vector4(0, 0, 0, 0), "an empty works")
	check("chariot_factory" in game.DOOR_TO_ROAD, "the chariot works faces the road")
	# The trireme wharf (ch. 48): stories, far views, ruins, the gantry's loop; on the coast as the fishery; its
	# timber used as she grows, the armour, her stages on the slip, nothing once she is launched.
	for story in game.BUILDING_STORIES["trireme_wharf"]:
		var twname: String = "trireme_wharf_" + story
		check(game._model(twname) != null and game._model(twname + "_lod1") != null and game._model(twname + "_ruin") != null,
			"trireme wharf model, far view and ruin: " + twname)
		check(game._model_material(twname).get_shader_parameter("loop_len") == 144, "the plank is hoisted in 144 frames: " + twname)
	check("trireme_wharf" in game.COAST_MODELS and not ("trireme_wharf" in game.DOOR_TO_ROAD), "the wharf turns to the water")
	check(game._model("trireme") != null and game._model("trireme_lod1") != null, "the trireme on the water and her far view")
	check(game._model_material("trireme").get_shader_parameter("loop_len") == 48, "her oars pull in 48 frames")
	check(game.BOAT_WALKERS.get("trireme", "") == "trireme" and game.BOAT_MIDDLE["trireme"] == 1.5,
		"the trireme walker sails as her model, her middle on the 3 x 3 plot's")
	# The frigate wharf (ch. 48a): the trireme wharf's slip and stages, her orichalc (slot 5 waiting, slot 4 the
	# siphon on her finished), the frigate at sea with her fire from her wharf.
	for story in game.BUILDING_STORIES["frigate_wharf"]:
		var fwname: String = "frigate_wharf_" + story
		check(game._model(fwname) != null and game._model(fwname + "_lod1") != null and game._model(fwname + "_ruin") != null,
			"frigate wharf model, far view and ruin: " + fwname)
		check(game._model_material(fwname).get_shader_parameter("loop_len") == 144, "the plank is hoisted in 144 frames: " + fwname)
	check("frigate_wharf" in game.COAST_MODELS, "the frigate wharf turns to the water")
	var ori_cu: int = (game.STORE_GOODS.find("orichalc") + 1) * 5
	check(game.frigate_slots({"wood": 4, "armor": 4, "orichalc": 1}, 0, 0.3).z == (ori_cu + 1) << 8,
		"her orichalc waits on its pallet, no siphon while she is unfinished")
	check(game.frigate_slots({"wood": 4, "armor": 4, "orichalc": 1}, 0, 0.8).z == (ori_cu + 1) | ((ori_cu + 1) << 8),
		"finished with orichalc in: the siphon on her foredeck")
	check(game.frigate_slots({"wood": 4, "armor": 4}, 0, 0.8).z == 0, "finished without orichalc: no siphon")
	check(game.frigate_slots({"wood": 4, "armor": 4}, 0, 0.8).x == game.wharf_slots({"wood": 4, "armor": 4}, 0, 0.8).x,
		"her timber and armour as the trireme wharf's")
	check(game._model("frigate") != null and game._model("frigate_lod1") != null
		and game._model_material("frigate").get_shader_parameter("loop_len") == 48, "the frigate at sea rows in 48 frames")
	check(game.ship_fire_slots({"atlantean_fire": 1}).z == ori_cu + 1 and game.ship_fire_slots({}).z == 0,
		"at sea her siphon only with her wharf's fire")
	check(game.BOAT_WALKERS.get("frigate", "") == "frigate", "the frigate walker sails as her model")
	# The palace (ch. 49): three stories, each with its far view and ruin; its pennants fly in 58 frames, always (no
	# workers); its front to the camera in both orientations.
	for story in game.BUILDING_STORIES["palace"]:
		var pname: String = "palace_" + story
		check(game._model(pname) != null and game._model(pname + "_lod1") != null and game._model(pname + "_ruin") != null,
			"palace model, far view and ruin: " + pname)
		check(game._model_material(pname).get_shader_parameter("loop_len") == 58, "the pennants fly in 58 frames: " + pname)
	check(game.palace_turn(0) == 0 and game.palace_turn(1) == 1 and game.palace_turn(2) == 0 and game.palace_turn(3) == 1,
		"the palace's front south when it lies 9x6, east when 6x9")
	var arm_cu: int = (game.STORE_GOODS.find("armor") + 1) * 5
	check(game.wharf_slots({"wood": 4, "armor": 4}, 0, 0.0) == Vector4((wood_cu + 4) | ((arm_cu + 4) << 8), 0, 0, 0),
		"all in, not begun: four stacks of timber, four loads of armour, an empty slip")
	check(game.wharf_slots({"wood": 4, "armor": 4}, 0, 0.3) == Vector4((wood_cu + 2) | ((arm_cu + 4) << 8), wood_cu + 2, 0, 0),
		"her ribs up, two stacks of timber used")
	check(game.wharf_slots({"wood": 4, "armor": 4}, 0, 0.8) == Vector4((arm_cu + 4) << 8, (wood_cu + 1) << 8, 0, 0),
		"the last quarter: she stands finished, the timber used")
	check(game.wharf_slots({"wood": 1, "armor": 0}, 1, 0.0) == Vector4(wood_cu + 1, 0, 0, 0),
		"launched: an empty slip, the timber for the next coming in")
	# The observatory (ch. 41): stories, far views, ruins, the armillary sphere's loop.
	for story in game.BUILDING_STORIES["observatory"]:
		var obname: String = "observatory_" + story
		check(game._model(obname) != null and game._model(obname + "_lod1") != null and game._model(obname + "_ruin") != null,
			"observatory model, far view and ruin: " + obname)
		check(game._model_material(obname).get_shader_parameter("loop_len") == 192, "the armillary sphere in 192 frames: " + obname)
	check("observatory" in game.DOOR_TO_ROAD, "the observatory faces the road")
	# The armory (ch. 40): stories, far views, ruins, the hammer's loop; the bronze in, the armour out.
	for story in game.BUILDING_STORIES["armory"]:
		var arname: String = "armory_" + story
		check(game._model(arname) != null and game._model(arname + "_lod1") != null and game._model(arname + "_ruin") != null,
			"armory model, far view and ruin: " + arname)
		check(game._model_material(arname).get_shader_parameter("loop_len") == 96, "the armourer's hammer in 96 frames: " + arname)
	var ar_bz: int = (game.STORE_GOODS.find("bronze") + 1) * 5
	var ar_u: int = (game.STORE_GOODS.find("armor") + 1) * 5
	check(game.armory_slots(3, 0) == Vector4(ar_bz + 3, 0, 0, 0), "three loads of bronze, no armour waiting")
	check(game.armory_slots(5, 6) == Vector4((ar_bz + 3) | ((ar_u + 4) << 8), 0, 0, 0), "three ingots and four sets at most")
	check("armory" in game.DOOR_TO_ROAD, "the armory faces the road")
	# The sculpture studio (ch. 39): stories, far views, ruins, the hammer's loop; the bronze in, the statues out.
	for story in game.BUILDING_STORIES["sculpture_studio"]:
		var scname: String = "sculpture_studio_" + story
		check(game._model(scname) != null and game._model(scname + "_lod1") != null and game._model(scname + "_ruin") != null,
			"sculpture studio model, far view and ruin: " + scname)
		check(game._model_material(scname).get_shader_parameter("loop_len") == 96, "the chasing hammer in 96 frames: " + scname)
	var bz_u: int = (game.STORE_GOODS.find("bronze") + 1) * 5
	var sc_u: int = (game.STORE_GOODS.find("sculpture") + 1) * 5
	check(game.sculpture_slots(4, 0) == Vector4(bz_u + 4, 0, 0, 0), "four loads of bronze, no statue waiting")
	check(game.sculpture_slots(1, 5) == Vector4((bz_u + 1) | ((sc_u + 2) << 8), 0, 0, 0), "two statues shown at most")
	check("sculpture_studio" in game.DOOR_TO_ROAD, "the sculpture studio faces the road")
	# The tax office (ch. 50): stories, far views, ruins, the balance's loop, its door to the road.
	for story in game.BUILDING_STORIES["tax_office"]:
		var txname: String = "tax_office_" + story
		check(game._model(txname) != null and game._model(txname + "_lod1") != null and game._model(txname + "_ruin") != null,
			"tax office model, far view and ruin: " + txname)
		check(game._model_material(txname).get_shader_parameter("loop_len") == 96, "the balance swings in 96 frames: " + txname)
	check("tax_office" in game.DOOR_TO_ROAD, "the tax office's door looks at the road")
	# The trade pier (ch. 53): stories, far views, ruins, the crane's loop; turned to the water as the fishery; its
	# bays in the storehouse's way, the foods first, then the goods.
	for story in game.BUILDING_STORIES["pier"]:
		var piname: String = "pier_" + story
		check(game._model(piname) != null and game._model(piname + "_lod1") != null and game._model(piname + "_ruin") != null,
			"pier model, far view and ruin: " + piname)
		check(game._model_material(piname).get_shader_parameter("loop_len") == 288, "the crane works in 288 frames: " + piname)
	check("pier" in game.COAST_MODELS and not ("pier" in game.DOOR_TO_ROAD), "the pier turns to the water")
	var fish_pu: int = (game.STORE_GOODS.find("fish") + 1) * 5
	var wine_pu: int = (game.STORE_GOODS.find("wine") + 1) * 5
	check(game.store_slots({"wine": 5, "fish": 3}, game.PIER_ORDER) == Vector4((fish_pu + 3) | ((wine_pu + 4) << 8), wine_pu + 1, 0, 0),
		"the pier's fish before its wine, 4 loads a bay")
	# The partner city's merchant ship (ch. 53a): whole, her sail filling in 72 frames, her middle on the pier's plot.
	check(game._model("trade_ship") != null and game._model("trade_ship_lod1") != null
		and game._model_material("trade_ship").get_shader_parameter("loop_len") == 72, "the merchant ship, her far view, her sail in 72 frames")
	check(game.BOAT_WALKERS.get("trade_ship", "") == "trade_ship" and game.BOAT_MIDDLE["trade_ship"] == 2.0
		and "trade_ship" in game.WHOLE_BOATS, "the trade ship walker sails whole as her model, her middle on the 4 x 4 plot's")
	# The people (docs/STYL-POSTACI.md ch. 12): models/people.json lists per walker role the people built from the
	# generator's cards; each one's model, far view and loop (24 frames a second): the walk's frames, its first again,
	# the idle's (every 2/24 s), its first again. The walk is played by the distance walked (half a stride is half
	# the walk, a whole stride the start), the idle while standing, inside its own frames.
	game.load_people(game.models_dir)
	var walker_types := {}
	for w in JSON.parse_string(FileAccess.get_file_as_string("res://data/walkers.json")):
		walker_types[w["id"]] = true
	var n_people := 0
	var people_bad: Array = []
	for role in game.people:
		if not walker_types.has(role) or game.people[role].size() != 2:
			people_bad.append(role)
		for person in game.people[role]:
			n_people += 1
			var wbm: String = person["model"]
			var frames: int = int(person["frames"]) + int(person["idle_frames"]) + 2 \
				+ (int(person["work_frames"]) + 1 if person.has("work_frames") else 0)
			if game._model(wbm) == null or game._model(wbm + "_lod1") == null \
					or game._model_material(wbm).get_shader_parameter("loop_len") != frames:
				people_bad.append(wbm)
				continue
			if not (is_equal_approx(game.walk_second(wbm, game.walker_stride[wbm] * 0.5), game.walker_cycle[wbm] * 0.5)
					and fposmod(game.walk_second(wbm, game.walker_stride[wbm] * 3.0) + 0.001, game.walker_cycle[wbm]) < 0.002):
				people_bad.append(wbm + " walk")
			var idle_at := float(person["idle_at"])
			var idle_end := idle_at + int(person["idle_frames"]) / 24.0
			if not (is_equal_approx(game.walker_cycle[wbm], int(person["frames"]) / 24.0)
					and is_equal_approx(idle_at, (int(person["frames"]) + 1) / 24.0)
					and game.idle_second(wbm, 0.0, 5) >= idle_at and game.idle_second(wbm, 0.0, 5) < idle_end
					and game.idle_second(wbm, float(person["idle"]) * 0.999, 5) < idle_end
					and is_equal_approx(game.idle_second(wbm, 1.0, 5), game.idle_second(wbm, 1.0 + float(person["idle"]), 5))):
				people_bad.append(wbm + " idle")
			if person.has("work_frames"):  # the work after the idle and its closing frame (bo_person WORK)
				var work_at := float(person["work_at"])
				var work_end := work_at + int(person["work_frames"]) / 24.0
				if not (is_equal_approx(work_at, idle_end + 1.0 / 24.0) and game.walker_work.has(wbm)
						and game.work_second(wbm, 0.0, 5) >= work_at and game.work_second(wbm, 0.0, 5) < work_end
						and is_equal_approx(game.work_second(wbm, 1.0, 5), game.work_second(wbm, 1.0 + float(person["work"]), 5))):
					people_bad.append(wbm + " work")
			# The body is skinned (bo_people.py): vertices that follow a second bone carry it and its weight in
			# UV2.y (1 - UV2.y = bone + weight, the weight at most 0.5), read by building.gdshader.
			var blended := 0
			var bad_skin := 0
			var wmesh: Mesh = game._model(wbm)
			for si in wmesh.get_surface_count():
				var uv2s: PackedVector2Array = wmesh.surface_get_arrays(si)[Mesh.ARRAY_TEX_UV2]
				for uv in uv2s:
					var second := 1.0 - uv.y
					if second > 0.5:
						blended += 1
						if second - floor(second) > 0.505 or floor(second) < 1.0:
							bad_skin += 1
			if blended <= 500 or bad_skin != 0:
				people_bad.append("%s skin %d/%d" % [wbm, blended, bad_skin])
	check(n_people == 98 and people_bad.is_empty(),
		"98 people of 49 walker roles, each a model, a far view, a walk played by the distance and a body bent at the joints (%s)" % [people_bad])
	var wb1: String = game.person_model("water_bearer", 987654)
	check(wb1 != "" and wb1 == game.person_model("water_bearer", 987654) and game.person_model("water_bearer", 987655) != wb1,
		"a walker's id picks one person of its role, the same each time")
	game._add_walker(987654, "water_bearer")
	var wbn: MeshInstance3D = game.walker_nodes[987654]
	check(wbn.mesh == game._model(wb1) and wbn.has_meta("person"), "a water bearer walks as his model, not a capsule")
	# Standing (STYL-POSTACI ch. 7 point 5): a walker that has not moved for WALKER_STILL seconds plays the idle.
	var still_at: float = game.person_second(wb1, 0.25, 5.0, 987654)
	check(game.person_second(wb1, 0.25, 0.1, 987654) == game.walk_second(wb1, 0.25)
		and still_at == game.idle_second(wb1, 5.0 - game.WALKER_STILL, 987654)
		and still_at >= float(game.walker_idle[wb1][0]), "a standing walker plays the idle part of its loop")
	# Work at a target (STYL-POSTACI ch. 7 point 6): a miner, lumberjack or stonecutter standing at its rock or tree
	# (WalkerPhase::AtTarget) plays its stroke; the water bearer has none and stands; walking it walks.
	var works: Array = []
	for role in game.people:
		for person in game.people[role]:
			if game.walker_work.has(person["model"]):
				works.append(role)
	var mn: String = game.person_model("miner", 987654)
	check(works == ["stonecutter", "stonecutter", "miner", "miner", "lumberjack", "lumberjack"] or (works.size() == 6
			and works.count("miner") == 2 and works.count("lumberjack") == 2 and works.count("stonecutter") == 2),
		"the miners, lumberjacks and stonecutters, and no others, have a work part (%s)" % [works])
	check(game.person_second(mn, 0.25, 5.0, 987654, game.PHASE_AT_TARGET) == game.work_second(mn, 5.0 - game.WALKER_STILL, 987654)
		and game.person_second(mn, 0.25, 5.0, 987654, 0) == game.idle_second(mn, 5.0 - game.WALKER_STILL, 987654)
		and game.person_second(mn, 0.25, 0.1, 987654, game.PHASE_AT_TARGET) == game.walk_second(mn, 0.25)
		and game.person_second(wb1, 0.25, 5.0, 987654, game.PHASE_AT_TARGET) == still_at,
		"a miner at its rock swings, standing elsewhere it idles; a water bearer at a target idles")
	check(is_equal_approx(game.work_heading(Vector2(1, 0)), game.boat_heading(1))
		and is_equal_approx(game.work_heading(Vector2(0, -1)), game.boat_heading(0))
		and is_equal_approx(game.work_heading(Vector2(0, 1)), game.boat_heading(2))
		and is_equal_approx(absf(game.work_heading(Vector2(-1, 0))), absf(game.boat_heading(3))),
		"a worker faces its rock or tree as a walker faces its heading")
	wbn.queue_free()
	game.walker_nodes.erase(987654)
	# The trading post (ch. 54): three stories, each with its far view and ruin; the steelyard weighs in 240 frames; it
	# does not turn (its yard and bays to the camera, as the storehouse); its bays as the pier's.
	check(game.BUILDING_STORIES["trading_post"] == ["horse", "rugs", "kerykeion"], "the trading post's three stories")
	for story in game.BUILDING_STORIES["trading_post"]:
		var tpname: String = "trading_post_" + story
		check(game._model(tpname) != null and game._model(tpname + "_lod1") != null and game._model(tpname + "_ruin") != null,
			"trading post model, far view and ruin: " + tpname)
		check(game._model_material(tpname).get_shader_parameter("loop_len") == 240, "the steelyard weighs in 240 frames: " + tpname)
	check(not ("trading_post" in game.COAST_MODELS) and not ("trading_post" in game.DOOR_TO_ROAD), "the trading post does not turn")
	# The college (ch. 55): three stories, each with its far view and ruin; the compass turns in 192 frames; its door
	# to the road.
	check(game.BUILDING_STORIES["college"] == ["athena", "scrolls", "klepsydra"], "the college's three stories")
	for story in game.BUILDING_STORIES["college"]:
		var coname: String = "college_" + story
		check(game._model(coname) != null and game._model(coname + "_lod1") != null and game._model(coname + "_ruin") != null,
			"college model, far view and ruin: " + coname)
		check(game._model_material(coname).get_shader_parameter("loop_len") == 192, "the compass draws in 192 frames: " + coname)
	check("college" in game.DOOR_TO_ROAD, "the college's door looks at the road")
	# The library (ch. 61): three stories, each with its far view and ruin; the reading stand's rods turn in 192
	# frames; its door to the road.
	check(game.BUILDING_STORIES["bibliotheke"] == ["scribe", "papyrus", "map"], "the library's three stories")
	for story in game.BUILDING_STORIES["bibliotheke"]:
		var lbname: String = "bibliotheke_" + story
		check(game._model(lbname) != null and game._model(lbname + "_lod1") != null and game._model(lbname + "_ruin") != null,
			"library model, far view and ruin: " + lbname)
		check(game._model_material(lbname).get_shader_parameter("loop_len") == 192, "the roll winds in 192 frames: " + lbname)
	check("bibliotheke" in game.DOOR_TO_ROAD, "the library's door looks at the road")
	# The university (ch. 62): three stories, each with its far view and ruin; the model of the heavens turns in 288
	# frames (12 s); its door to the road.
	check(game.BUILDING_STORIES["university"] == ["dioptra", "collection", "herbs"], "the university's three stories")
	for story in game.BUILDING_STORIES["university"]:
		var unname: String = "university_" + story
		check(game._model(unname) != null and game._model(unname + "_lod1") != null and game._model(unname + "_ruin") != null,
			"university model, far view and ruin: " + unname)
		check(game._model_material(unname).get_shader_parameter("loop_len") == 288, "the heavens turn in 288 frames: " + unname)
	check("university" in game.DOOR_TO_ROAD, "the university's door looks at the road")
	# The laboratory (ch. 63): three stories, each with its far view and ruin; the water wheel, the gears and Hero's
	# ball turn in 192 frames (8 s); its door to the road.
	check(game.BUILDING_STORIES["laboratory"] == ["screw", "clock", "organ"], "the laboratory's three stories")
	for story in game.BUILDING_STORIES["laboratory"]:
		var laname: String = "laboratory_" + story
		check(game._model(laname) != null and game._model(laname + "_lod1") != null and game._model(laname + "_ruin") != null,
			"laboratory model, far view and ruin: " + laname)
		check(game._model_material(laname).get_shader_parameter("loop_len") == 192, "the wheel turns in 192 frames: " + laname)
	check("laboratory" in game.DOOR_TO_ROAD, "the laboratory's door looks at the road")
	# The inventors' workshop (ch. 64): three stories, each with its far view and ruin; the shear legs lift the block
	# in 192 frames (8 s); its door to the road.
	check(game.BUILDING_STORIES["inventors_workshop"] == ["pump", "automaton", "hodometer"], "the inventors' workshop's three stories")
	for story in game.BUILDING_STORIES["inventors_workshop"]:
		var iwname: String = "inventors_workshop_" + story
		check(game._model(iwname) != null and game._model(iwname + "_lod1") != null and game._model(iwname + "_ruin") != null,
			"inventors' workshop model, far view and ruin: " + iwname)
		check(game._model_material(iwname).get_shader_parameter("loop_len") == 192, "the block rises in 192 frames: " + iwname)
	check("inventors_workshop" in game.DOOR_TO_ROAD, "the inventors' workshop's door looks at the road")
	# The museum (ch. 65): two stories, each with its far view and ruin; the dial turns in 288 frames (12 s); its
	# door to the road.
	check(game.BUILDING_STORIES["museum"] == ["ketos", "vases"], "the museum's two stories")
	for story in game.BUILDING_STORIES["museum"]:
		var muname: String = "museum_" + story
		check(game._model(muname) != null and game._model(muname + "_lod1") != null and game._model(muname + "_ruin") != null,
			"museum model, far view and ruin: " + muname)
		check(game._model_material(muname).get_shader_parameter("loop_len") == 288, "the dial turns in 288 frames: " + muname)
	check("museum" in game.DOOR_TO_ROAD, "the museum's door looks at the road")
	# The baths (ch. 68): three stories, each with its far view, no ruin (no risk of fire or of falling); no workers, the
	# water runs while they stand.
	check(game.BUILDING_STORIES["baths"] == ["labrum", "shell", "towels"], "the baths' three stories")
	for story in game.BUILDING_STORIES["baths"]:
		var baname: String = "baths_" + story
		check(game._model(baname) != null and game._model(baname + "_lod1") != null and game._model(baname + "_ruin") == null,
			"baths model and far view, no ruin: " + baname)
	var bath_mi := MeshInstance3D.new()
	bath_mi.mesh = game._model("baths_labrum")
	game.add_child(bath_mi)
	game._set_look(bath_mi, {"age_days": 10, "type": "baths", "workers": 0})
	check(bath_mi.get_instance_shader_parameter("working") == 1.0, "the baths' water runs with no workers")
	bath_mi.queue_free()
	# The Greek decorations (ch. 70): three stories each, every one with its far view and no ruin (no risk of fire
	# or of falling); the fish pond's water moves with no workers.
	var decor := {"column": ["doric", "ionic", "corinthian"], "park": ["olive", "cypress", "oleander"],
		"bench": ["laurel", "cypress", "pots"], "flower_garden": ["urn", "cypress", "well"], "gazebo": ["vine", "roses", "ivy"],
		"hedge_maze": ["herm", "cypress", "urn"], "fish_pond": ["lilies", "bridge", "island"]}
	for dtype in decor:
		check(game.BUILDING_STORIES[dtype] == decor[dtype], "the decoration's three stories: " + dtype)
		for story in decor[dtype]:
			var dname: String = dtype + "_" + story
			check(game._model(dname) != null and game._model(dname + "_lod1") != null and game._model(dname + "_ruin") == null,
				"decoration model and far view, no ruin: " + dname)
		check(game._model_name(dtype, 0, 7).begins_with(dtype + "_"), "a decoration takes a story's model: " + dtype)
	check("fish_pond" in game.ALWAYS_WORKING and not "park" in game.ALWAYS_WORKING, "the pond's water moves; a park has none")
	# Boulevards and avenues (ch. 71): each ornament tile turned to its road (the model's road east), the pieces taking
	# turns along the road, the same on both sides; the commemorative monument's nine stories (ch. 72, 75).
	var op: Array = game.ornament_piece("boulevard", Vector2i(4, 10), Vector2i(5, 10))  # road east: no turn
	check(op[1] == 0 and op[0] == "boulevard_column", "a boulevard tile west of its road: no turn, even row a column")
	op = game.ornament_piece("boulevard", Vector2i(6, 11), Vector2i(5, 11))  # road west: half a turn; odd row
	check(op[1] == 2 and op[0] == "boulevard_cypress", "a tile east of its road: half a turn, odd row a cypress")
	op = game.ornament_piece("avenue", Vector2i(7, 3), Vector2i(7, 4))  # road south: d 1 -> 2 needs k = 3
	check(op[1] == 3 and op[0] == "avenue_beds", "an avenue tile north of its road: three quarters, odd column a bed")
	op = game.ornament_piece("avenue", Vector2i(8, 5), Vector2i(8, 4))  # road north: k = 1
	check(op[1] == 1 and op[0] == "avenue_olive", "a tile south of its road: a quarter turn, even column an olive")
	# Columns side by side join with an arch (Z:154, ch. 76): every east or south neighbour makes a pair, a lone
	# column none; the model's far end (x 1.5 tiles) lands on the other column's middle, turned for a pair north-south.
	var cpairs: Array = game.arch_pairs({Vector2i(3, 3): 1, Vector2i(4, 3): 2, Vector2i(3, 4): 3, Vector2i(9, 9): 4})
	check(cpairs.size() == 2 and [Vector2i(3, 3), 0] in cpairs and [Vector2i(3, 3), 1] in cpairs, "arches between neighbouring columns")
	check((game.arch_transform(Vector2i(3, 3), 0) * Vector3(1.5, 0, 0.5)).distance_to(Vector3(4.5, 0, 3.5)) < 0.001
		and (game.arch_transform(Vector2i(3, 3), 1) * Vector3(1.5, 0, 0.5)).distance_to(Vector3(3.5, 0, 4.5)) < 0.001
		and (game.arch_transform(Vector2i(3, 3), 1) * Vector3(0.5, 0, 0.5)).distance_to(Vector3(3.5, 0, 3.5)) < 0.001,
		"an arch spans from one column's middle to the other's")
	check(game._model("column_arch") != null and game._model("column_arch_lod1") != null, "the arch's model and far view")
	var mons: Array = ["statue", "column", "trophy", "sphere", "lyre", "prow", "herald", "exedra", "rotunda"]
	var snames: Array = ["boulevard_column", "boulevard_cypress", "avenue_olive", "avenue_beds"]
	for st in mons:
		snames.append("commemorative_monument_" + st)
	for sname in snames:
		check(game._model(sname) != null and game._model(sname + "_lod1") != null and game._model(sname + "_ruin") == null,
			"street piece or monument: model and far view, no ruin: " + sname)
	check(game.BUILDING_STORIES["commemorative_monument"] == mons, "the monument's nine stories (ch. 72, 75)")
	# The monument's model by what it was earned for (save v52): every kind of data/monuments.json has a story, each
	# story is one of the nine; a monument with no kind (an older save) keeps its story by id.
	var mkinds: Array = []
	for m in JSON.parse_string(FileAccess.get_file_as_string("res://data/monuments.json")):
		if m["kind"] == "commemorative":
			mkinds.append(m["id"])
	for k in mkinds:
		check(game.MONUMENT_STORY.has(k) and game.MONUMENT_STORY[k] in mons, "a story for the monument kind " + k)
	check(game._model_name("commemorative_monument", 0, 7, false, {"monument": "colony"}) == "commemorative_monument_prow",
		"a colony's monument is the ship")
	check(game._model_name("commemorative_monument", 0, 7, false, {"monument": "games_host"}) == "commemorative_monument_rotunda",
		"the games' monument is the rotunda")
	check(game._model_name("commemorative_monument", 0, 7, false, {}) == "commemorative_monument_" + game.building_story("commemorative_monument", 7),
		"a monument with no kind: its story by id")
	# The sanctuaries (ch. 78): the foundation and the steps at once, the rest with the loads built in, whole when
	# complete; the Grove of Dionysus has its model and far view, its front toward the camera as the palace's.
	check(game._model("sanctuary_dionysus") != null and game._model("sanctuary_dionysus_lod1") != null, "the Grove of Dionysus has a model")
	check(game._model_name("sanctuary_dionysus", 0, 7) == "sanctuary_dionysus", "the grove's model is its type's")
	# The shrine's god (R-024, STYL-BUDOWLI ch. 79): a model per god and size over the shrine, in its place.
	for size in game.SHRINES:
		for god in ["zeus", "poseidon", "hades", "hera", "demeter", "athena", "artemis", "apollo", "atlas", "ares", "hephaestus",
				"aphrodite", "hermes", "dionysus"]:
			check(game._model(game.shrine_statue(size, god)) != null and game._model(game.shrine_statue(size, god) + "_lod1") != null,
				"the god of the shrine: " + game.shrine_statue(size, god))
	check(game.shrine_statue("shrine_minor", "") == "shrine_minor_statue_poseidon", "a shrine with no god (before v53): Poseidon")
	var fake: Dictionary = game.sim.get_buildings()[0].duplicate()  # every key a building has, then a shrine's
	fake.merge({"id": 999001, "building_type": "shrine_standard", "width": 6, "height": 6, "dedication": "hera", "parent": 0}, true)
	game._add_building(fake)
	var shrine_node: Node3D = game.building_nodes[999001]
	check(shrine_node.has_node("Statue") and str(shrine_node.get_node("Statue").get_meta("piece_model")) == "shrine_standard_statue_hera"
		and shrine_node.get_node("Statue").transform == shrine_node.get_node("Model").transform, "Hera on the shrine's pedestal, in its place")
	game.building_nodes.erase(999001)
	shrine_node.queue_free()
	# The sky pillars (STYL-BUDOWLI ch. 80): a model, its far view and its ruin for each size; placed, the monument
	# shows its model (its building phase from the loads built in, sanctuary_build), not the layers of bare blocks.
	var sky_w := {"monument_to_the_sky_small": 5, "monument_to_the_sky_standard": 6, "monument_to_the_sky_grand": 8}
	for size in sky_w:
		check(game._model(size) != null and game._model(size + "_lod1") != null and game._model(size + "_ruin") != null
			and game._model_name(size, 0, 7) == size, "the sky pillar has its model, far view and ruin: " + size)
	var sky: Dictionary = game.sim.get_buildings()[0].duplicate()
	sky.merge({"id": 999002, "building_type": "monument_to_the_sky_grand", "width": 8, "height": 8, "levels": 3, "built": 1,
		"parent": 0}, true)
	game._add_building(sky)
	var sky_node: Node3D = game.building_nodes[999002]
	check(sky_node.has_node("Model") and str(sky_node.get_node("Model").get_meta("piece_model", "")) in ["", "monument_to_the_sky_grand"]
		and sky_node.get_meta("levels_shown", -1) == -1, "the great sky pillar shows its model, not the layers")
	game.building_nodes.erase(999002)
	sky_node.queue_free()
	# The stepped tombs (STYL-BUDOWLI ch. 81): a model, its far view and its ruin for each size; placed, the monument
	# shows its model (its building phase from the loads built in, sanctuary_build), not the layers of bare blocks.
	var pyr_w := {"pyramid_modest": 3, "pyramid_standard": 5, "pyramid_great": 7, "pyramid_majestic": 9}
	for size in pyr_w:
		check(game._model(size) != null and game._model(size + "_lod1") != null and game._model(size + "_ruin") != null
			and game._model_name(size, 0, 7) == size, "the stepped tomb has its model, far view and ruin: " + size)
	var pyr: Dictionary = game.sim.get_buildings()[0].duplicate()
	pyr.merge({"id": 999003, "building_type": "pyramid_majestic", "width": 9, "height": 9, "levels": 5, "built": 1,
		"parent": 0}, true)
	game._add_building(pyr)
	var pyr_node: Node3D = game.building_nodes[999003]
	check(pyr_node.has_node("Model") and str(pyr_node.get_node("Model").get_meta("piece_model", "")) in ["", "pyramid_majestic"]
		and pyr_node.get_meta("levels_shown", -1) == -1, "the royal stepped tomb shows its model, not the layers")
	game.building_nodes.erase(999003)
	pyr_node.queue_free()
	for oly in ["altar_of_olympus", "temple_of_olympus", "pyramid_of_the_pantheon", "observatory_kosmika",
			"museum_atlantika"]:  # STYL-BUDOWLI ch. 82-86
		check(game._model(oly) != null and game._model(oly + "_lod1") != null and game._model(oly + "_ruin") != null
			and game._model_name(oly, 0, 7) == oly, "the monument of Olympus has its model, far view and ruin: " + oly)
	check("altar_of_olympus" in game.ALWAYS_WORKING, "the altar of Olympus: its eternal fire always burns")
	check(game._model("sanctuary_hermes") != null and game._model("sanctuary_hermes_lod1") != null
		and game._model_name("sanctuary_hermes", 0, 7) == "sanctuary_hermes", "Hermes' Refuge has a model")
	check(game._model("sanctuary_aphrodite") != null and game._model("sanctuary_aphrodite_lod1") != null
		and game._model_name("sanctuary_aphrodite", 0, 7) == "sanctuary_aphrodite", "Aphrodite's sanctuary has a model")
	check(game._model("sanctuary_ares") != null and game._model("sanctuary_ares_lod1") != null
		and game._model_name("sanctuary_ares", 0, 7) == "sanctuary_ares", "the sanctuary of Ares has a model")
	check(game._model("sanctuary_hephaestus") != null and game._model("sanctuary_hephaestus_lod1") != null
		and game._model_name("sanctuary_hephaestus", 0, 7) == "sanctuary_hephaestus", "the sanctuary of Hephaestus has a model")
	check(game._model("sanctuary_artemis") != null and game._model("sanctuary_artemis_lod1") != null
		and game._model_name("sanctuary_artemis", 0, 7) == "sanctuary_artemis", "the sanctuary of Artemis has a model")
	check(game._model("sanctuary_apollo") != null and game._model("sanctuary_apollo_lod1") != null
		and game._model_name("sanctuary_apollo", 0, 7) == "sanctuary_apollo", "the sanctuary of Apollo has a model")
	check(game._model("sanctuary_athena") != null and game._model("sanctuary_athena_lod1") != null
		and game._model_name("sanctuary_athena", 0, 7) == "sanctuary_athena", "the sanctuary of Athena has a model")
	check(game._model("sanctuary_atlas") != null and game._model("sanctuary_atlas_lod1") != null
		and game._model_name("sanctuary_atlas", 0, 7) == "sanctuary_atlas", "the sanctuary of Atlas has a model")
	check(game._model("sanctuary_demeter") != null and game._model("sanctuary_demeter_lod1") != null
		and game._model_name("sanctuary_demeter", 0, 7) == "sanctuary_demeter", "the sanctuary of Demeter has a model")
	check(game._model("sanctuary_hera") != null and game._model("sanctuary_hera_lod1") != null
		and game._model_name("sanctuary_hera", 0, 7) == "sanctuary_hera", "the sanctuary of Hera has a model")
	check(game._model("sanctuary_hades") != null and game._model("sanctuary_hades_lod1") != null
		and game._model_name("sanctuary_hades", 0, 7) == "sanctuary_hades", "the sanctuary of Hades has a model")
	check(game._model("sanctuary_poseidon") != null and game._model("sanctuary_poseidon_lod1") != null
		and game._model_name("sanctuary_poseidon", 0, 7) == "sanctuary_poseidon", "the sanctuary of Poseidon has a model")
	check(game._model("sanctuary_zeus") != null and game._model("sanctuary_zeus_lod1") != null
		and game._model_name("sanctuary_zeus", 0, 7) == "sanctuary_zeus", "the sanctuary of Zeus has a model")
	check(game._model("sanctuary_poseidon_citadel") != null and game._model("sanctuary_poseidon_citadel_lod1") != null
		and game._model_name("sanctuary_poseidon_citadel", 0, 7) == "sanctuary_poseidon_citadel", "the Citadel of Poseidon has a model")
	check(is_equal_approx(game.sanctuary_build({"sanctuary_loads_total": 49, "sanctuary_loads_needed": 49}), game.SANCTUARY_FOUNDATION)
		and game.sanctuary_build({"sanctuary_loads_total": 50, "sanctuary_loads_needed": 25}) > 0.55
		and game.sanctuary_build({"sanctuary_loads_total": 50, "sanctuary_loads_needed": 25}) < 0.65
		and game.sanctuary_build({"sanctuary_loads_total": 50, "sanctuary_loads_needed": 0}) < 1.0
		and game.sanctuary_build({"sanctuary_loads_total": 50, "sanctuary_loads_needed": 0, "sanctuary_complete": true}) == 1.0,
		"a sanctuary goes up with its loads")
	# The Hero's Hall (ch. 77): a statue for every hero of data/heroes.json, the hall's model by the hero living in it
	# (gdext `hero`), the waiting hall with its tripod while there is none; every model with its far view.
	for h in JSON.parse_string(FileAccess.get_file_as_string("res://data/heroes.json")):
		var hid := String(h["id"])
		check(hid in game.HERO_STATUES and game._model("heros_hall_" + hid) != null and game._model("heros_hall_" + hid + "_lod1") != null,
			"a statue in the Hero's Hall for " + hid)
	check(game._model("heros_hall") != null and game._model("heros_hall_lod1") != null, "the waiting Hero's Hall has a model")
	check(game._model_name("heros_hall", 0, 7, false, {"hero": "jason"}) == "heros_hall_jason", "Jason's hall shows Jason")
	check(game._model_name("heros_hall", 0, 7, false, {"hero": ""}) == "heros_hall" and game._model_name("heros_hall", 0, 7) == "heros_hall",
		"a hall with no hero yet waits with its tripod")
	# The Atlantean decorations (ch. 73-74): three stories each, every one with its far view and no ruin; the bird basin's
	# and the water garden's water moves with no workers.
	var adecor := {"bird_bath": ["doves", "shells", "flowers"], "short_obelisk": ["waves", "sun", "coral"],
		"tall_obelisk": ["marble", "teal", "spiral"], "water_park": ["jets", "cascade", "lilies"],
		"shell_garden": ["scallop", "conch", "pearl"], "sundial": ["bowl", "floor", "ring"],
		"dolphin_sculpture": ["leap", "pair", "sphere"], "orrery": ["ring", "pool", "stars"], "spring": ["cleft", "shell", "steps"],
		"topiary": ["spirals", "tiers", "dolphin"], "stone_circle": ["lintels", "menhirs", "altar"]}
	for atype in adecor:
		check(game.BUILDING_STORIES[atype] == adecor[atype], "the Atlantean decoration's three stories: " + atype)
		for story in adecor[atype]:
			var aname: String = atype + "_" + story
			check(game._model(aname) != null and game._model(aname + "_lod1") != null and game._model(aname + "_ruin") == null,
				"Atlantean decoration model and far view, no ruin: " + aname)
	for wtype in ["water_park", "bird_bath", "dolphin_sculpture", "orrery", "spring"]:
		check(wtype in game.ALWAYS_WORKING, "its water or its stars move with no workers: " + wtype)
	for still in ["sundial", "topiary", "stone_circle", "shell_garden"]:
		check(not still in game.ALWAYS_WORKING, "nothing moves: " + still)
	game._model_material("orrery_ring")
	check(game.loop_materials.get("orrery_ring") != null, "the orrery's stars turn in a loop (its own baked material)")
	# Walls, towers, gates (ch. 69): a wall's piece and turn by its neighbours (N E S W), a turn by k quarters taking
	# the model's direction d to d - k; every piece and story has its model and far view, no ruin; Atlantis's tower;
	# the gate a quarter turn when 3x5.
	var picks := [[[false, false, false, false], ["post", 0]], [[false, false, false, true], ["end", 0]],
		[[true, false, false, false], ["end", 3]], [[false, true, false, false], ["end", 2]],
		[[true, false, true, false], ["straight", 1]], [[false, true, false, true], ["straight", 0]],
		[[false, false, true, true], ["corner", 0]], [[true, true, false, false], ["corner", 2]],
		[[true, false, false, true], ["corner", 3]], [[true, true, true, false], ["tee", 1]],
		[[false, true, true, true], ["tee", 0]], [[true, true, true, true], ["cross", 0]]]
	for pk in picks:
		check(game.wall_pick(pk[0]) == pk[1], "wall piece by its neighbours %s: %s" % [str(pk[0]), str(game.wall_pick(pk[0]))])
	for piece in game.WALL_PIECES:
		for d in game.WALL_PIECES[piece]:
			for k in 4:  # the model's joins, turned, are the neighbours that picked it
				var near := [false, false, false, false]
				for dd in game.WALL_PIECES[piece]:
					near[(dd - k + 4) % 4] = true
				check(game.wall_pick(near)[0] == piece, "wall piece %s turned %d picked back" % [piece, k])
		for story in game.FORT_STORIES:
			var wname: String = "wall_%s_%s" % [piece, story]
			check(game._model(wname) != null and game._model(wname + "_lod1") != null and game._model(wname + "_ruin") == null,
				"wall model and far view, no ruin: " + wname)
	for story in game.FORT_STORIES:
		for fname in ["tower_" + story, "tower_atlantean_" + story, "gatehouse_" + story, "gatehouse_atlantean_" + story]:
			check(game._model(fname) != null and game._model(fname + "_lod1") != null and game._model(fname + "_ruin") == null,
				"fortification model and far view, no ruin: " + fname)
	check(game.fort_model("tower", 7, "", true).begins_with("tower_atlantean_") and
		not game.fort_model("tower", 7, "", false).begins_with("tower_atlantean_"), "Atlantis's towers have their own model")
	check(game.fort_model("gatehouse", 7, "", true).begins_with("gatehouse_atlantean_") and
		not game.fort_model("gatehouse", 7, "", false).begins_with("gatehouse_atlantean_"), "Atlantis's gates have their own model")
	check(game.fort_model("wall", 12, "tee", false) == game.fort_model("wall", 17, "tee", false), "six walls in a row share a story")
	check("tower" in game.DOOR_TO_ROAD, "the tower's door (the model's south) looks at the road its sentries come by")
	check(game.gate_turn(0) == 0 and game.gate_turn(1) == 1 and game.gate_turn(2) == 0 and game.gate_turn(3) == 1,
		"the gate turns a quarter when 3x5")
	var saved_forts: Dictionary = game.fort_tiles.duplicate()
	game.fort_tiles = {Vector2i(50, 50): 1, Vector2i(49, 50): 2, Vector2i(50, 51): 3}
	check(game.wall_pick(game._wall_near(Vector2i(50, 50))) == ["corner", 0], "a wall with walls west and south is a corner")
	game.fort_tiles = saved_forts
	# The elite house (ch. 67): the vacant plot, four levels with three stories each, their far views and ruins; the
	# model by the core's level (0-3), population and abandonment.
	check(game._model("elite_housing_0") != null and game._model("elite_housing_0_lod1") != null, "the elite house's vacant plot")
	for lv in range(1, 5):
		for st in game.ELITE_STORIES:
			var elname := "elite_housing_%d_%s" % [lv, st]
			check(game._model(elname) != null and game._model(elname + "_lod1") != null and game._model(elname + "_ruin") != null
				and game._ruin_material(elname + "_ruin") != null, "elite house model, far view and ruin: " + elname)
	var est: String = game.elite_story(7)
	check(game.elite_model(0, 0, false, 7) == "elite_housing_0" and game.elite_model(0, 6, false, 7) == "elite_housing_1_" + est
		and game.elite_model(3, 20, false, 7) == "elite_housing_4_" + est
		and game.elite_model(1, 0, true, 7) == "elite_housing_2_" + est + "_ruin", "the elite house's model by its state")
	check(game._model_material("elite_housing_2_" + est + "_ruin") == game._ruin_material("elite_housing_2_" + est + "_ruin"),
		"an abandoned elite house lies as its ruin")
	check("elite_housing" in game.DOOR_TO_ROAD, "the elite house's gate looks at the road")
	# The hippodrome (ch. 66): a piece per stade, each with its far view, no ruin (no risks); the piece and its turn
	# by the neighbours (boot.gd hippodrome_pieces).
	for piece in ["straight", "corner", "finish", "crosswalk_0", "crosswalk_1", "crosswalk_2", "crosswalk_3"]:
		var hiname: String = "hippodrome_" + piece
		check(game._model(hiname) != null and game._model(hiname + "_lod1") != null and game._model(hiname + "_ruin") == null,
			"hippodrome piece and far view, no ruin: " + hiname)
	var small: Dictionary = game.hippodrome_pieces([Vector2i(4, 4), Vector2i(0, 0), Vector2i(4, 0), Vector2i(8, 0), Vector2i(0, 4),
		Vector2i(8, 4)], {})
	check(small[Vector2i(0, 0)] == ["corner", 1] and small[Vector2i(8, 0)] == ["corner", 0]
		and small[Vector2i(0, 4)] == ["corner", 2] and small[Vector2i(8, 4)] == ["corner", 3],
		"the hippodrome's corners turn their arcs round the loop")
	check(small[Vector2i(4, 4)] == ["finish", 0] and small[Vector2i(4, 0)] == ["straight", 2],
		"the first straight carries the finish; the straights' stands face away from the loop")
	var ring: Array = []
	for at in [Vector2i(0, 0), Vector2i(4, 0), Vector2i(8, 0), Vector2i(8, 4), Vector2i(8, 8), Vector2i(4, 8), Vector2i(0, 8),
			Vector2i(0, 4)]:
		ring.append(at)
	var roads := {}
	for k in 4:
		roads[Vector2i(5, k)] = true  # a crosswalk across the north stade, its second column
		roads[Vector2i(8 + k, 4)] = true  # and across the east stade, its first row
	var big: Dictionary = game.hippodrome_pieces(ring, roads)
	check(big[Vector2i(4, 0)] == ["crosswalk_2", 2] and big[Vector2i(8, 4)] == ["crosswalk_3", 1],
		"a crosswalk's model by its column after the stade's turn")
	check(big[Vector2i(4, 8)] == ["finish", 0] and big[Vector2i(0, 4)] == ["straight", 3],
		"the west straight's stands west, the south one's south")
	check(game.crosswalk_deck(0.02) == 0.0 and absf(game.crosswalk_deck(4.0) - 1.075) < 1e-6
		and absf(game.crosswalk_deck(7.98 - 0.715) - 0.5375) < 1e-6, "the footbridge: stairs at both ends, the deck at 2.15 m")
	check(game.hippodrome_local(Vector2(8, 2), Vector2i(4, 0), 1).is_equal_approx(Vector2(4, 8)),
		"a quarter-turned stade's east middle is its model's south edge (its stands)")
	check(game.hippodrome_loop(ring).size() == 8 and game.hippodrome_loop([Vector2i(0, 0), Vector2i(4, 0), Vector2i(8, 0),
		Vector2i(12, 0)]).is_empty(), "a closed loop is ordered, a line is not a loop")
	# The podium (ch. 56): three stories, each with its far view and ruin; the water clock runs in 192 frames; its
	# front (the speaker's side) to the road.
	check(game.BUILDING_STORIES["podium"] == ["olive", "teacher", "tripod"], "the podium's three stories")
	for story in game.BUILDING_STORIES["podium"]:
		var pdname: String = "podium_" + story
		check(game._model(pdname) != null and game._model(pdname + "_lod1") != null and game._model(pdname + "_ruin") != null,
			"podium model, far view and ruin: " + pdname)
		check(game._model_material(pdname).get_shader_parameter("loop_len") == 192, "the water clock runs in 192 frames: " + pdname)
	check("podium" in game.DOOR_TO_ROAD, "the podium faces the road")
	# The gymnasium (ch. 57): three stories, each with its far view and ruin; the sack swings in 192 frames; its door
	# to the road.
	check(game.BUILDING_STORIES["gymnasium"] == ["loutron", "discus", "oil"], "the gymnasium's three stories")
	for story in game.BUILDING_STORIES["gymnasium"]:
		var gyname: String = "gymnasium_" + story
		check(game._model(gyname) != null and game._model(gyname + "_lod1") != null and game._model(gyname + "_ruin") != null,
			"gymnasium model, far view and ruin: " + gyname)
		check(game._model_material(gyname).get_shader_parameter("loop_len") == 192, "the sack swings in 192 frames: " + gyname)
	check("gymnasium" in game.DOOR_TO_ROAD, "the gymnasium's door looks at the road")
	# The drama school (ch. 58): three stories, each with its far view and ruin; the periaktoi turn in 192 frames;
	# its door to the road.
	check(game.BUILDING_STORIES["drama_school"] == ["dionysus", "masks", "choregic"], "the drama school's three stories")
	for story in game.BUILDING_STORIES["drama_school"]:
		var drname: String = "drama_school_" + story
		check(game._model(drname) != null and game._model(drname + "_lod1") != null and game._model(drname + "_ruin") != null,
			"drama school model, far view and ruin: " + drname)
		check(game._model_material(drname).get_shader_parameter("loop_len") == 192, "the periaktoi turn in 192 frames: " + drname)
	check("drama_school" in game.DOOR_TO_ROAD, "the drama school's door looks at the road")
	# The theatre (ch. 59), the drama school's amphitheatre grown to 5x5: three stories, each with its far view and
	# ruin; the periaktoi turn in 192 frames; its door to the road.
	check(game.BUILDING_STORIES["theater"] == ["dionysus", "masks", "mechane"], "the theatre's three stories")
	for story in game.BUILDING_STORIES["theater"]:
		var thname: String = "theater_" + story
		check(game._model(thname) != null and game._model(thname + "_lod1") != null and game._model(thname + "_ruin") != null,
			"theatre model, far view and ruin: " + thname)
		check(game._model_material(thname).get_shader_parameter("loop_len") == 192, "the periaktoi turn in 192 frames: " + thname)
	check("theater" in game.DOOR_TO_ROAD, "the theatre's door looks at the road")
	# The stadium (ch. 60): three stories, each with its far view and ruin; the starting gate drops in 192 frames;
	# turned as the palace (its gate south at 10x5, east at 5x10).
	check(game.BUILDING_STORIES["stadium"] == ["apollo", "prizes", "judges"], "the stadium's three stories")
	for story in game.BUILDING_STORIES["stadium"]:
		var sdname: String = "stadium_" + story
		check(game._model(sdname) != null and game._model(sdname + "_lod1") != null and game._model(sdname + "_ruin") != null,
			"stadium model, far view and ruin: " + sdname)
		check(game._model_material(sdname).get_shader_parameter("loop_len") == 192, "the starting gate drops in 192 frames: " + sdname)
	check(game.palace_turn(0) == 0 and game.palace_turn(1) == 1, "the stadium turns a quarter when it lies 5x10")
	# The water crossing (ch. 51): a model and a far view per length 1-8, no ruin (no risks); its name by its length,
	# turned a quarter when it runs east-west; the large one's deck (bo_crossing.py deck_z) lifts the walkers on it.
	for span in range(1, 9):
		var xcname := "water_crossing_%d" % span
		check(game._model(xcname) != null and game._model(xcname + "_lod1") != null and game._model(xcname + "_ruin") == null,
			"water crossing model and far view, no ruin: " + xcname)
	check(game.crossing_deck(3, 1.5) == 0.0 and game.crossing_deck(1, 0.5) == 0.0, "the small crossing lies at the ground")
	check(game.crossing_deck(8, 0.0) == 0.0 and absf(game.crossing_deck(8, 4.0) - 1.0) < 1e-6
		and game.crossing_deck(8, 8.0) < 1e-6, "the large crossing: 0 at its ends, 1 tile (2 m) over its middle")
	check(absf(game.crossing_deck(6, 1.5) - 0.7403) < 1e-3, "the deck's curve as the model's (deck_z(6, 3 m) = 1.48 m)")
	game.crossing_tiles[Vector2i(70, 5)] = [987654, Vector2i(70, 5), 6, true]
	game.crossing_tiles[Vector2i(71, 5)] = [987654, Vector2i(70, 5), 6, true]
	check(game._model_name("water_crossing", 0, 987654) == "water_crossing_6", "the crossing's model by its length")
	check(absf(game.crossing_height(Vector2(71.5, 5.5)) - game.crossing_deck(6, 1.5)) < 1e-6
		and game.crossing_height(Vector2(69.5, 5.5)) == 0.0, "a walker on the crossing stands on its deck, off it on the ground")
	game.crossing_tiles.erase(Vector2i(70, 5))
	game.crossing_tiles.erase(Vector2i(71, 5))
	# The Atlantean bridge (ch. 52): a model and a far view per length, no ruin; it rises at every length (ships pass).
	for span in range(1, 9):
		var brname := "bridge_%d" % span
		check(game._model(brname) != null and game._model(brname + "_lod1") != null and game._model(brname + "_ruin") == null,
			"bridge model and far view, no ruin: " + brname)
	check(absf(game.crossing_deck(1, 0.5, true) - 0.375) < 1e-6 and game.crossing_deck(1, 0.0, true) == 0.0,
		"the one-tile bridge rises 0.375 tiles (0.75 m) over its middle")
	check(absf(game.crossing_deck(8, 4.0, true) - 1.1) < 1e-6, "the longest bridge rises 1.1 tiles (2.2 m)")
	game.crossing_tiles[Vector2i(70, 5)] = [987655, Vector2i(70, 5), 2, false, true]
	check(game._model_name("bridge", 0, 987655) == "bridge_2", "the bridge's model by its length")
	check(absf(game.crossing_height(Vector2(70.5, 5.5)) - game.crossing_deck(2, 0.5, true)) < 1e-6,
		"a walker on the bridge stands on its hump")
	game.crossing_tiles.erase(Vector2i(70, 5))
	# The mint (ch. 38): stories, far views, ruins, the hammer's loop; the silver baskets, the flans at 200 units.
	for story in game.BUILDING_STORIES["mint"]:
		var mtname: String = "mint_" + story
		check(game._model(mtname) != null and game._model(mtname + "_lod1") != null and game._model(mtname + "_ruin") != null,
			"mint model, far view and ruin: " + mtname)
		check(game._model_material(mtname).get_shader_parameter("loop_len") == 96, "the hammer strikes in 96 frames: " + mtname)
	var mint_u: int = (game.STORE_GOODS.find("bronze") + 1) * 5
	check(game.mint_slots({}) == Vector4(0, 0, 0, 0), "a new mint: no silver, no flans")
	check(game.mint_slots({"silver": 25}) == Vector4(mint_u + 1, 0, 0, 0), "one trip of silver: a basket")
	check(game.mint_slots({"silver": 200}) == Vector4((mint_u + 3) | ((mint_u + 1) << 8), 0, 0, 0),
		"200 units: three baskets and the flans on the table")
	check(game.mint_slots({"silver": 300}) == Vector4((mint_u + 4) | ((mint_u + 1) << 8), 0, 0, 0), "full: four baskets")
	check("mint" in game.DOOR_TO_ROAD, "the mint's door looks at the road")
	# The foundry (ch. 37): stories, far views, ruins, the bellows' loop; the ore brought in, the bronze waiting.
	for story in game.BUILDING_STORIES["foundry"]:
		var fname: String = "foundry_" + story
		check(game._model(fname) != null and game._model(fname + "_lod1") != null and game._model(fname + "_ruin") != null,
			"foundry model, far view and ruin: " + fname)
		check(game._model_material(fname).get_shader_parameter("loop_len") == 96, "the bellows blow in 96 frames: " + fname)
	var bronze_u: int = (game.STORE_GOODS.find("bronze") + 1) * 5
	check(game.extraction_slots("bronze", {"bronze": 25}, 3) == Vector4((bronze_u + 1) | ((bronze_u + 3) << 8), 0, 0, 0),
		"a basket of ore, three loads of bronze")
	check("foundry" in game.DOOR_TO_ROAD, "the foundry's door looks at the road")
	# The carding shed and its sheep (ch. 32): stories, far views, ruins, loops; bales of fleece, the sheep's fleece.
	for story in game.BUILDING_STORIES["carding_shed"]:
		var cname: String = "carding_shed_" + story
		check(game._model(cname) != null and game._model(cname + "_lod1") != null and game._model(cname + "_ruin") != null,
			"carding shed model, far view and ruin: " + cname)
		check(game._model_material(cname).get_shader_parameter("loop_len") == 96, "the shears and the card in 96 frames: " + cname)
	check(game._model("sheep") != null and game._model("sheep_lod1") != null, "the sheep's model and far view")
	check(game._model_material("sheep").get_shader_parameter("loop_len") == 96, "the sheep grazes in 96 frames")
	check(game.sheep_slots(0.0) == Vector4(6, 0, 0, 0) and game.sheep_slots(0.5) == Vector4(11, 0, 0, 0)
		and game.sheep_slots(1.0) == Vector4(16, 0, 0, 0), "the sheep shorn, half grown, in full fleece")
	check("carding_shed" in game.DOOR_TO_ROAD, "the carding shed's door looks at the road")
	# Sheep stroll about their tile, each its own way by its id, always the same way for the same id and time.
	var p1: Vector3 = game.sheep_pose(41, 12.5)
	check(p1 == game.sheep_pose(41, 12.5), "a sheep's stroll is the same for the same id and time")
	var heads := {}
	var near := true
	for sid in range(1, 40):
		for k in 30:
			var q: Vector3 = game.sheep_pose(sid, k * 1.7)
			near = near and absf(q.x) <= 0.36 and absf(q.y) <= 0.36
			if k == 0:
				heads[snappedf(q.z, 0.01)] = true
	check(near, "a sheep keeps within 0.35 tile of its tile's middle")
	check(heads.size() > 20, "the sheep face many ways (%d headings of 39)" % heads.size())
	var moved := false
	for k in 60:
		moved = moved or Vector2(game.sheep_pose(7, k * 0.5).x, game.sheep_pose(7, k * 0.5).y).distance_to(
			Vector2(game.sheep_pose(7, 0.0).x, game.sheep_pose(7, 0.0).y)) > 0.15
	check(moved, "a sheep walks from one grazing spot to the other")
	# The winery (ch. 31): stories, far views, ruins, the loop; grapes in, wine out.
	for story in game.BUILDING_STORIES["winery"]:
		var wname: String = "winery_" + story
		check(game._model(wname) != null and game._model(wname + "_lod1") != null and game._model(wname + "_ruin") != null,
			"winery model, far view and ruin: " + wname)
		check(game._model_material(wname).get_shader_parameter("loop_len") == 192, "the winery's paddle goes round in 192 frames: " + wname)
	var wgr: int = (game.STORE_GOODS.find("grapes") + 1) * 5
	var wwi: int = (game.STORE_GOODS.find("wine") + 1) * 5
	check(game.press_slots(2, 5, "grapes", "wine") == Vector4(wgr + 2 | ((wwi + 4) << 8), 0, 0, 0),
		"the winery's baskets (up to 3) and amphorae (up to 4)")
	check("winery" in game.DOOR_TO_ROAD, "the winery's door looks at the road")
	# The olive press (ch. 30): stories, far views, ruins, the mill's loop; olives in, oil out.
	for story in game.BUILDING_STORIES["olive_press"]:
		var pname: String = "olive_press_" + story
		check(game._model(pname) != null and game._model(pname + "_lod1") != null and game._model(pname + "_ruin") != null,
			"olive press model, far view and ruin: " + pname)
		check(game._model_material(pname).get_shader_parameter("loop_len") == 192, "the press's mill goes round once in 192 frames: " + pname)
	var pol: int = (game.STORE_GOODS.find("olives") + 1) * 5
	var poi: int = (game.STORE_GOODS.find("olive_oil") + 1) * 5
	check(game.press_slots(0, 0) == Vector4(0, 0, 0, 0) and game.press_slots(2, 0) == Vector4(pol + 2, 0, 0, 0)
		and game.press_slots(5, 9) == Vector4(pol + 3 | ((poi + 4) << 8), 0, 0, 0), "the press's baskets (up to 3) and amphorae (up to 4)")
	check("olive_press" in game.DOOR_TO_ROAD, "the press's door looks at the road")
	# The growers' lodge (ch. 29): stories, far views, ruins, the sieve's loop; olives and grapes apart; both plants.
	for story in game.BUILDING_STORIES["growers_lodge"]:
		var gname: String = "growers_lodge_" + story
		check(game._model(gname) != null and game._model(gname + "_lod1") != null and game._model(gname + "_ruin") != null,
			"growers' lodge model, far view and ruin: " + gname)
		check(game._model_material(gname).get_shader_parameter("loop_len") == 96, "the growers' sieve swings in 96 frames: " + gname)
	var gol: int = (game.STORE_GOODS.find("olives") + 1) * 5
	var ggr: int = (game.STORE_GOODS.find("grapes") + 1) * 5
	check(game.growers_slots({}) == Vector4(0, 0, 0, 0)
		and game.growers_slots({"olives": 300, "grapes": 500}) == Vector4(gol + 3, ggr + 4 | ((ggr + 1) << 8), 0, 0),
		"the growers' baskets: 3 of olives, all 5 of grapes")
	check(game._model("olive_tree") != null and game._model("grapevine") != null and game._model("olive_tree_lod1") != null
		and game._model("grapevine_lod1") != null, "the olive tree's and the vine's models and far views")
	check("growers_lodge" in game.DOOR_TO_ROAD, "the growers' lodge's door looks at the road")
	# The orange tenders' lodge (ch. 28): each story's model, far view, ruin and loop (the steelyard, 4 s); its crates
	# by the loads waiting; the orange tree's model, far view and its fruit's six stages by ripeness.
	for story in game.BUILDING_STORIES["orange_tenders_lodge"]:
		var oname: String = "orange_tenders_lodge_" + story
		check(game._model(oname) != null and game._model(oname + "_lod1") != null and game._model(oname + "_ruin") != null,
			"orange tenders' lodge model, far view and ruin: " + oname)
		check(game._model_material(oname).get_shader_parameter("loop_len") == 96, "the lodge's steelyard rocks in 96 frames: " + oname)
	var oc: int = (game.STORE_GOODS.find("oranges") + 1) * 5
	check(game.crate_slots("oranges", 0) == Vector4(0, 0, 0, 0) and game.crate_slots("oranges", 2) == Vector4(oc + 2, 0, 0, 0)
		and game.crate_slots("oranges", 5) == Vector4(oc + 4 | ((oc + 1) << 8), 0, 0, 0), "the lodge's crates: none, 2, all 5")
	check(game._model("orange_tree") != null and game._model("orange_tree_lod1") != null, "the orange tree's model and far view")
	check(game.tree_slots(0.0) == Vector4(6, 0, 0, 0) and game.tree_slots(0.5) == Vector4(21, 0, 0, 0)
		and game.tree_slots(1.0) == Vector4(31, 0, 0, 0), "an orange tree's fruit: bare (stage 0), half ripe (stage 3), ripe (stage 5)")
	check("orange_tenders_lodge" in game.DOOR_TO_ROAD, "the lodge's door looks at the road")
	# The urchin quay (ch. 26): each story's model, far view, ruin and loop (the rinsing basket, 4 s); its baskets
	# by the loads waiting; its north to the water as the fishery's.
	for story in game.BUILDING_STORIES["urchin_quay"]:
		var uname: String = "urchin_quay_" + story
		check(game._model(uname) != null and game._model(uname + "_lod1") != null and game._model(uname + "_ruin") != null,
			"urchin quay model, far view and ruin: " + uname)
		check(game._model_material(uname).get_shader_parameter("loop_len") == 96, "the urchin quay's basket dips in 96 frames: " + uname)
	var uc: int = (game.STORE_GOODS.find("urchins") + 1) * 5
	check(game.urchin_slots(0) == Vector4(0, 0, 0, 0) and game.urchin_slots(3) == Vector4(uc + 3, 0, 0, 0)
		and game.urchin_slots(5) == Vector4(uc + 4 | ((uc + 1) << 8), 0, 0, 0),
		"the urchin quay's baskets: none, 3 of 5, all 5")
	check(game._model_name("urchin_quay", 0, 7) == "urchin_quay_" + game.building_story("urchin_quay", 7),
		"an urchin quay takes one of its stories' models")
	# The fisherman's boat (ch. 25): her model and loop (the sail in the wind, 3 s), her heading, her sail unfurling.
	check(game._model("fishery_boat") != null and game._model_material("fishery_boat").get_shader_parameter("loop_len") == 72,
		"the fishing boat's model and her sail's loop of 72 frames")
	check(is_equal_approx(game.boat_heading(1), 0.0) and is_equal_approx(game.boat_heading(0), PI / 2.0)
		and is_equal_approx(game.boat_heading(3), PI), "a boat's bow to her heading")
	check(is_equal_approx(game.sail_build(0.0), 0.9) and is_equal_approx(game.sail_build(game.SAIL_UNFURL_S), 1.0)
		and game.sail_build(1.0) > 0.92 and game.sail_build(1.0) < 0.97, "her sail unfurls strip by strip after she sets out")
	# Agoras and stalls (docs/STYL-BUDOWLI.md ch. 18): every model and its far view; a stall's goods from its units;
	# each agora's road lane (the model's x 4-6 m) on the road; each stall turned to its road, or to the camera.
	for kind in ["common_agora", "grand_agora"]:
		check(game._model(kind) != null and game._model(kind + "_lod1") != null, "agora model and far view: " + kind)
	for kind in game.STALL_STORIES:
		for story in game.STALL_STORY_NAMES:
			check(game._model(kind + "_" + story) != null and game._model(kind + "_" + story + "_lod1") != null,
				"stall model and far view: %s_%s" % [kind, story])
	check(game.stall_goods({"wheat": 5, "olive_oil": 0, "fleece": 3}) == (1 | 1 << 6 | 1 << 1)
		and game.stall_goods({}) == 0 and game.stall_goods({"armor": 1, "horses": 2}) == (1 << 4 | 1 << 5)
		and game.stall_goods({"chariot": 1}) == 1 << 15,
		"a stall's goods from its units")
	var agoras := 0
	var lanes_ok := true
	var stalls := 0
	var stalls_ok := true
	for b in game.sim.get_buildings():
		var node: Node3D = game.building_nodes.get(b["id"])
		if node == null or not node.has_node("Model"):
			continue
		var mi: MeshInstance3D = node.get_node("Model")
		if b["type"] in game.AGORAS:
			agoras += 1
			for along in [1.0, 6.0, 11.0]:  # the road lane's middle (x 5 m) along the model
				var p: Vector3 = mi.transform * Vector3(2.5, 0, along / 2.0)
				lanes_ok = lanes_ok and game._road_at(int(floor(p.x)), int(floor(p.z)))
		elif game.STALL_STORIES.has(b["type"]):
			stalls += 1
			var side: int = game.stall_road_side(b["x"], b["y"], b["parent"])
			var want: int = side if side < 2 else side - 2
			stalls_ok = stalls_ok and mi.get_meta("turn") == want \
				and int(mi.get_instance_shader_parameter("goods")) == game.stall_goods(b.get("stall_units", {}))
	check(agoras > 0 and lanes_ok, "every agora's road lane lies on the road (%d agoras)" % agoras)
	check(stalls > 0 and stalls_ok, "every stall faces its road or the camera, and shows the goods it holds (%d)" % stalls)
	# Roadblocks (docs/STYL-BUDOWLI.md ch. 17): every roadblock tile carries its model, laid across its road, in its
	# story; both stories occur and each has its far view.
	var rstories := {}
	for i in 30:
		var rname: String = "roadblock_" + game.roadblock_story(i)
		rstories[rname] = true
		check(game._model(rname) != null and game._model(rname + "_lod1") != null, "roadblock model and far view: " + rname)
	check(rstories.size() == 2, "both roadblock stories occur")
	var blocks := 0
	var blocks_ok := true
	for i in game.road_tiles:
		if not game.sim.get_tile(i % mw, i / mw)["roadblock"]:
			continue
		blocks += 1
		var rb: MeshInstance3D = game.roadblock_nodes.get(i)
		blocks_ok = blocks_ok and rb != null and rb.mesh != null \
			and rb.get_meta("model") == "roadblock_" + game.roadblock_story(i) \
			and rb.get_meta("turn") == game.roadblock_turn(i % mw, i / mw)
	check(blocks > 0 and blocks_ok and game.roadblock_nodes.size() == blocks,
		"every roadblock has its model, story and turn (%d of %d)" % [game.roadblock_nodes.size(), blocks])
	# The turn lays the barrier across the road: a road north-south turns it, west-east does not.
	var ns_ok := false
	var ew_ok := false
	for i in game.roadblock_nodes:
		var bx: int = i % mw
		var by: int = i / mw
		var ns: bool = game._road_at(bx, by - 1) and game._road_at(bx, by + 1) and not game._road_at(bx - 1, by) \
			and not game._road_at(bx + 1, by)
		var ew: bool = game._road_at(bx - 1, by) and game._road_at(bx + 1, by) and not game._road_at(bx, by - 1) \
			and not game._road_at(bx, by + 1)
		ns_ok = ns_ok or (ns and game.roadblock_turn(bx, by) == 1)
		ew_ok = ew_ok or (ew and game.roadblock_turn(bx, by) == 0)
	check(ns_ok and ew_ok, "a roadblock on a north-south road turns, one on a west-east road does not")
	var goods_ok := true  # the props of a house's goods follow its stock (docs/ASSETY.md)
	for b in game.sim.get_buildings():
		var node: Node3D = game.building_nodes.get(b["id"])
		if node == null or not node.has_meta("model") or not b.has("house_goods"):
			continue
		var want := 0
		for g in 6:  # an elite house's armour and horses too
			want |= (1 << g) if b["house_goods"][g] > 0 else 0
		goods_ok = goods_ok and int((node.get_node("Model") as MeshInstance3D).get_instance_shader_parameter("goods")) == want
	check(goods_ok, "every house shows the goods it holds")
	var elite_ok := true  # an elite house's model by its state (boot.gd elite_model)
	var elite_n := 0
	for b in game.sim.get_buildings():
		var enode: Node3D = game.building_nodes.get(b["id"])
		if b["type"] != "elite_housing" or enode == null or not enode.has_meta("model"):
			continue
		elite_n += 1
		elite_ok = elite_ok and String(enode.get_meta("model")) == game.elite_model(b["house_level"], b["population"],
			b.get("abandoned", false), b["id"])
	check(elite_ok, "every elite house shows its plot, level or ruin (%d)" % elite_n)
	check(game._model("granary") != null and game._model("hippodrome") == null, "a granary has a model, the hippodrome keeps its box")
	# Two views of a house: the far one at the start, brick by brick once the camera comes close.
	var house_node: Node3D = null
	for id in game.building_nodes:
		if game.building_nodes[id].has_meta("model") and String(game.building_nodes[id].get_meta("model")).begins_with("common_housing"):
			house_node = game.building_nodes[id]
			break
	var far_tris: int = (house_node.get_node("Model") as MeshInstance3D).mesh.get_faces().size() / 3
	game.cam.size = 14.0
	game._place_camera()
	var close_tris: int = (house_node.get_node("Model") as MeshInstance3D).mesh.get_faces().size() / 3
	check(game.lod_close and close_tris > 5 * far_tris, "close up the house shows its bricks: %d vs %d triangles" % [close_tris, far_tris])
	game.cam.size = 44.0
	game._place_camera()
	var aw = ui.army_world
	aw.toggle_army()
	check(aw.army.visible and aw.army_box.get_child_count() > 2, "the army panel lists the companies")
	aw.call_all()
	game.sim.step(1)
	check(game.sim.get_companies()[0]["status"] != 0, "Call All mustered the first company")
	game.sim.set_company_tactic(0, 1)
	game.sim.step(1)
	check(game.sim.get_companies()[0]["tactic"] == 1, "the tactic of a company changed (Z:138)")
	aw.refresh_army()
	var trow: Container = aw.army_box.get_child(2)
	check(trow.get_child(1) is OptionButton, "a tactic picker in each company row")
	aw.start_move(0)
	check(not aw.army.visible, "the panel steps aside for the tap on the map")
	ui.tap(Vector2i(40, 20))
	game.sim.step(1)
	var c0: Dictionary = game.sim.get_companies()[0]
	check(c0["x"] == 40 and c0["y"] == 20, "the tap moved the standard: %s" % [c0])
	# Groups 1-5 (Z:137): the first company in group 2, the group's row moves it by one tap.
	aw.toggle_army()
	aw.assign_group([0], 2)
	check(aw.group_members(2) == [0], "the company is in group 2")
	var grow: Container = aw.army_box.get_child(2)
	check((grow.get_child(0) as Label).text.contains("2"), "a row for group 2 above the companies")
	(grow.get_child(2) as Button).pressed.emit()
	check(aw.moving == [0] and not aw.army.visible, "the group's Move takes its companies")
	ui.tap(Vector2i(42, 22))
	game.sim.step(1)
	c0 = game.sim.get_companies()[0]
	check(c0["x"] == 42 and c0["y"] == 22, "the group moved by one tap: %s" % [c0])
	aw.assign_group([0], 0)
	check(aw.group_members(2).is_empty(), "the company out of the group")
	# A rectangle on the map picks the companies whose standards stand in it (Z:137); another drops them.
	aw.start_select(false)
	check(ui.mode == "select" and not aw.army.visible and ui.drag_kind() == "rect", "the next drag on the map selects")
	ui.begin_drag(Vector2i(38, 18))
	ui.drag_to(Vector2i(44, 24))
	ui.end_drag()
	check(aw.chosen.has(0) and aw.army.visible and ui.mode == "", "the company at (42, 22) is selected: %s" % [aw.chosen])
	var crow: Container = aw.army_box.get_child(2)
	check((crow.get_child(0) as Label).text == tr("ui.chosen_line") % aw.chosen.size(), "a row for the selection leads the list")
	aw.start_select(true)
	ui.begin_drag(Vector2i(41, 21))
	ui.drag_to(Vector2i(43, 23))
	ui.end_drag()
	check(not aw.chosen.has(0), "a second rectangle drops it from the selection")
	aw.toggle_world()
	check(aw.world.visible and aw.world_box.get_child(1) == aw.world_map, "the world panel opens on the map (Z:170)")
	check(aw.world_map.cities.size() == game.sim.get_cities().size(), "every city on the map")
	aw.world_map.size = Vector2(800, 340)
	aw.world_map.picked.call(1)
	check(aw.city == 1 and (aw.world_box.get_child(2) as Label).text.begins_with(ui._city_name(1)), "a tap on a city shows its row")
	check(aw.world_map.city_at(aw.world_map.city_pos(1)) == 1, "the tap finds the city under the finger")
	aw.world_map.picked.call(0)
	var panel_text := ""
	for n in aw.world_box.get_children():
		panel_text += (n.text + "\n") if n is Label else ""
	check(panel_text.contains(tr("ui.city_history")), "the city panel lists its history (Z:171): %s" % panel_text)
	check(game.sim.get_cities()[0]["map_x"] >= 0, "the demo cities have their places on the map (L-135)")
	# The buttons themselves: under the city's line, Gift, the good to pick, Ask, Help, Strike, Attack, Raid.
	var row: HFlowContainer = aw.world_orders()
	var before: int = game.sim.get_cities()[0]["opinion"]
	var treasury: int = game.sim.get_treasury()
	(row.get_child(0) as Button).pressed.emit()
	game.sim.step(1)
	check(game.sim.get_cities()[0]["opinion"] > before or game.sim.get_treasury() < treasury, "the Gift button gives 500 dr")
	row = aw.world_orders()
	var pick: OptionButton = row.get_child(1)
	check(pick.item_count > 1, "the goods of Corinth to choose from: %d" % pick.item_count)
	pick.select(1)
	var asked_before: int = game.sim.get_cities()[0]["opinion"]
	(row.get_child(2) as Button).pressed.emit()
	game.sim.step(1)
	check(game.sim.get_cities()[0]["opinion"] < asked_before, "the Ask button sent a request (every city's opinion -10)")
	aw.toggle_world()
	ui.toggle_report()

	# Save and restore: a second scene loads the file and shows the same buildings.
	game.use_save = true
	game.save_path = "user://test_autosave.bo"
	game.save_game()
	var again = (load("res://scenes/boot.tscn") as PackedScene).instantiate()
	again.save_path = "user://test_autosave.bo"
	root.add_child(again)
	var saved_hash: String = game.sim.get_state_hash()
	check(again.sim.get_tick() == game.sim.get_tick() + 1, "the save was loaded (one tick on after _ready)")
	check(again.building_nodes.size() == again.sim.get_buildings().size(), "every building restored on screen: %d vs %d" % [again.building_nodes.size(), again.sim.get_buildings().size()])
	var copy := BoSimulation.new()
	copy.start_scenario("res://data", "res://scenarios/demo.json")
	copy.load(FileAccess.get_file_as_bytes("user://test_autosave.bo"))
	check(copy.get_state_hash() == saved_hash, "the file holds the state exactly")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_autosave.bo"))

	# The Atlantis demo (docs/DECYZJE.md 2026-11-27): its own map, an Atlantean city, Atlantean buildings only.
	var atl = (load("res://scenes/boot.tscn") as PackedScene).instantiate()
	atl.use_save = false
	atl.demo = "atlantis"
	root.add_child(atl)
	check(atl.sim.get_map_width() == 48 and atl.sim.get_scenario()["atlantean"], "the Atlantis demo starts")
	check(atl.ui.buildings_by_tab["science"].has("bibliotheke"), "the science tab in place of culture (P:10-13)")
	check(not atl.ui.buildings_by_tab.values().any(func(ids): return ids.has("theater")), "no Greek-only theater there")
	check(not game.ui.buildings_by_tab.values().any(func(ids): return ids.has("bibliotheke")), "no Atlantean ones in Greece")
	# A shrine is placed for a god with a sanctuary in the city (P:28, R-024): the god button, none at the start.
	var sgods: PackedStringArray = atl.sim.get_shrine_gods()
	atl.ui._select("shrine_minor")
	check(atl.ui.god_btn.visible and atl.ui.shrine_god == (sgods[0] if not sgods.is_empty() else ""),
		"the shrine's god button with the city's first god: '%s'" % atl.ui.shrine_god)
	if sgods.is_empty():
		atl.ui.tap(Vector2i(30, 10))
		check(atl.ui.confirm_btn.disabled and atl.ui.hint.text.contains(tr("build.shrine_no_sanctuary")),
			"no sanctuary, no shrine: Confirm off and the hint says why")
	atl.ui._select("bibliotheke")
	check(not atl.ui.god_btn.visible, "no god button for other buildings")
	atl.ui.cancel()
	# A crosswalk over a straight stade (P:14): the stade is drawn again with the crosswalk piece (ch. 66).
	for p in [Vector2i(13, 23), Vector2i(17, 23), Vector2i(21, 23), Vector2i(21, 27), Vector2i(21, 31), Vector2i(17, 31),
			Vector2i(13, 31), Vector2i(13, 27)]:  # where the demo's autopilot puts its ring
		atl.sim.place_building("hippodrome", p.x, p.y, 0)
	atl.sim.step(1)
	atl._handle_events(atl.sim.drain_events())
	var stade: int = atl.sim.get_tile(17, 23)["building"]
	var piece := func(id) -> String:
		return str(atl.building_nodes[id].get_meta("model", "")) if atl.building_nodes.has(id) else ""
	var plain: String = piece.call(stade)
	var corner: String = piece.call(atl.sim.get_tile(13, 23)["building"])
	atl.sim.place_building("crosswalk", 18, 23, 0)
	atl.sim.step(1)
	atl._handle_events(atl.sim.drain_events())
	check(atl.sim.get_tile(18, 25)["road"], "the crosswalk's tiles are road")
	check(plain == "hippodrome_finish" and corner == "hippodrome_corner", "the ring's first straight carries the finish: " + plain)
	check(piece.call(stade) == "hippodrome_crosswalk_2", "the stade is drawn again with the crosswalk: " + piece.call(stade))
	check(int(atl.building_nodes[stade].get_node("Model").get_meta("turn")) == 2, "the north stade's stands face north")
	check(absf(atl.crossing_height(Vector2(18.5, 25.0)) - 1.075) < 1e-3, "walkers cross on the footbridge's deck, 2.15 m over the track")
	check(atl.crossing_height(Vector2(18.5, 23.1)) < 0.2 and atl.crossing_height(Vector2(18.5, 26.9)) < 0.2,
		"walkers go up and down its stairs at both ends")
	check(atl.crossing_height(Vector2(20.5, 25.0)) == 0.0, "the stade beside the crosswalk lifts nobody")

	# The gods' demo (DECYZJE.md 2026-11-27): an adventure, the parent city's autopilot first, then the colony's.
	var gods = (load("res://scenes/boot.tscn") as PackedScene).instantiate()
	gods.use_save = false
	gods.demo = "gods"
	root.add_child(gods)
	var ad: Dictionary = gods.sim.get_adventure()
	check(ad.get("id", "") == "demo_gods" and ad["steps"] == 3 and not ad["in_colony"], "the gods' adventure starts in the parent city")
	check(gods.sim.get_map_width() == 92 and gods._build_order().ends_with("demo_gods_build.json"), "its map and autopilot")
	check(gods.DEMO_ORDER == ["greek", "atlantis", "gods", "atlantis_army", "atlantis_gods", "atlantis_elite", "heroes",
		"atlantis_wonders"], "the demo button goes through all eight")
	# The Atlantean army demo (P:15-19): its own city by the sea, Atlantean.
	var army = (load("res://scenes/boot.tscn") as PackedScene).instantiate()
	army.use_save = false
	army.demo = "atlantis_army"
	root.add_child(army)
	check(army.sim.get_map_width() == 72 and army._build_order().ends_with("demo_atlantis_army_build.json"), "the army demo's map and autopilot")
	var agods = (load("res://scenes/boot.tscn") as PackedScene).instantiate()
	agods.use_save = false
	agods.demo = "atlantis_gods"
	root.add_child(agods)
	check(agods.sim.get_map_width() == 64 and agods._build_order().ends_with("demo_atlantis_gods_build.json"), "the Atlantean gods demo's map and autopilot")
	# The wonders' demo (owner, 2026-12-10): every building type with a model is placed by some demo's autopilot.
	var wonders = (load("res://scenes/boot.tscn") as PackedScene).instantiate()
	wonders.use_save = false
	wonders.demo = "atlantis_wonders"
	root.add_child(wonders)
	check(wonders.sim.get_map_height() == 100 and wonders._build_order().ends_with("demo_atlantis_wonders_build.json"), "the wonders demo's map and autopilot")
	var placed := {}
	for id in wonders.DEMOS:
		for i in range(1, wonders.DEMOS[id].size()):
			var path: String = wonders.DEMOS[id][i]
			if not path.ends_with("_build.json"):
				continue
			for step in (JSON.parse_string(FileAccess.get_file_as_string(path)) as Dictionary)["steps"]:
				if step.has("place"):
					placed[step["place"]] = true
				if step.has("roadblock"):
					placed["roadblock"] = true
	var unplaced := []
	for b in JSON.parse_string(FileAccess.get_file_as_string("res://data/buildings.json")):
		if ResourceLoader.exists("res://models/%s.glb" % b["id"]) and not placed.has(b["id"]):
			unplaced.append(b["id"])
	check(unplaced.is_empty(), "every building type with a model is in a demo (missing: %s)" % [unplaced])
	wonders.queue_free()
	# The thin ink outline is on in the normal view (owner, 2026-11-28) and off over a special view's columns.
	var ink_on: bool = agods.outline.visible and agods.outline_level == agods.OUTLINE_DEFAULT
	# Special views (See ..., docs/gameplay/16): a column over each house in the water view, the rest flat.
	agods.set_overlay("water")
	check(ink_on and not agods.outline.visible, "the thin outline in the normal view, none in a special view")
	var houses := 0
	for b in agods.sim.get_buildings():
		houses += 1 if b.has("population") and b["population"] > 0 else 0
	check(agods.overlay_nodes.size() == agods.sim.get_overlay("water").size(), "a column for every house in the water view")
	check(agods.ui.legend.visible and agods.ui.legend_text.text == tr("legend.water"), "the legend tells what the columns measure")
	check(agods.ui.view_pick.selected == agods.OVERLAY_VIEWS.find("water") + 1, "the panel's view picker follows the view")
	agods.ui.view_pick.item_selected.emit(agods.OVERLAY_VIEWS.find("fire") + 1)
	check(agods.overlay == "fire" and agods.ui.legend_high.text == tr("legend.high_risk"), "picked on the panel: the fire view, its risk scale")
	agods.set_overlay("appeal")
	check(agods.overlay_nodes.is_empty(), "the appeal view tints the tiles, no columns")
	agods.set_overlay("")
	check(agods.overlay == "" and agods.overlay_nodes.is_empty(), "back to the normal view")
	check(agods.outline.visible, "the outline back with the normal view")
	check(not agods.ui.legend.visible, "no legend in the normal view")
	# A monument (P:26-28): its card holds the building, its layers show as it goes up.
	agods.sim.place_building("pyramid_modest", 30, 21, 0)
	agods.sim.step(1)
	agods._handle_events(agods.sim.drain_events())
	var pid: int = agods.sim.get_tile(30, 21)["building"]
	check(pid != 0, "a pyramid placed in the Atlantean gods demo")
	agods.ui._open_card(Vector2i(30, 21))
	check(agods.ui.hold_btn.visible and not agods.ui.hold_btn.button_pressed, "the monument's card offers to hold its building")
	agods.ui.hold_btn.button_pressed = true
	agods.ui._toggle_hold()
	agods.sim.step(1)
	var held := false
	for b in agods.sim.get_buildings():
		if b["id"] == pid:
			held = b["construction_paused"] and b["monument_levels"] == 2
	check(held, "held from the card; two layers for a modest pyramid")
	agods._update_monuments()
	# The modest stepped tomb has its model (STYL-BUDOWLI ch. 81): a bare site shows it at its first building phase
	# (sanctuary_build), not the layers of bare blocks.
	var site: Dictionary = {}
	for b in agods.sim.get_buildings():
		if b["id"] == pid:
			site = b
	var pnode: Node3D = agods.building_nodes[pid]
	check(pnode.has_node("Model") and pnode.get_meta("levels_shown", -1) == -1 and agods.sanctuary_build(site) <= agods.SANCTUARY_FOUNDATION + 0.01,
		"a bare site shows the tomb's model at its first building phase")
	finish("UI TESTS PASSED")
	return true
