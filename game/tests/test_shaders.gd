# Headless test that every shader of the game compiles (B-028: a broken building.gdshader passed test_ui, which
# never compiles a shader, and only the screenshots showed it). Godot 4.7's dummy renderer parses a shader's code
# when it is set, reports a fault through the error log and goes on; a Logger catches those reports here.
# The detector is proven first on a broken shader (docs/PRAKTYKI.md ch. 4: the test fails without the fix).
# Run: godot --headless --path game --script res://tests/test_shaders.gd
extends "res://tests/check.gd"

class Catch extends Logger:
	var errors: Array[String] = []

	func _log_error(_function: String, file: String, line: int, code: String, rationale: String,
			_editor_notify: bool, _error_type: int, _script_backtraces: Array[ScriptBacktrace]) -> void:
		errors.append("%s:%d %s %s" % [file, line, code, rationale])

	func _log_message(message: String, error: bool) -> void:
		if error and message.contains("SHADER ERROR"):
			errors.append(message.strip_edges())

var catch := Catch.new()

func compile(code: String) -> Array[String]:
	catch.errors.clear()
	var s := Shader.new()
	s.code = code
	s.get_shader_uniform_list()  # makes sure the server has the code
	return catch.errors.duplicate()

func shaders(dir: String) -> Array[String]:
	var out: Array[String] = []
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gdshader") or f.ends_with(".gdshaderinc"):
			out.append(dir.path_join(f))
	for d in DirAccess.get_directories_at(dir):
		if not d.begins_with("."):
			out.append_array(shaders(dir.path_join(d)))
	return out

func _init() -> void:
	OS.add_logger(catch)
	print("(the shader error below is expected: the detector's own check)")
	check(compile("shader_type spatial;\nvoid fragment() { ALBEDO = vec3(1.0, 0.0 ; }\n").size() > 0,
		"a broken shader is caught (the detector works)")
	check(compile("shader_type spatial;\nvoid fragment() { ALBEDO = vec3(1.0); }\n").is_empty(),
		"a sound shader passes")
	var found := shaders("res://")
	check(found.size() >= 4, "the game's shaders are found (%d)" % found.size())
	for path in found:
		if path.ends_with(".gdshaderinc"):
			continue  # compiled through the shaders that include it
		var errors := compile(FileAccess.get_file_as_string(path))
		check(errors.is_empty(), "%s compiles: %s" % [path, "; ".join(errors)])
	finish("SHADER TESTS PASSED (%d shaders)" % found.size())
