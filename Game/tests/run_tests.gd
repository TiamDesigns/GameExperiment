extends SceneTree
## Runs every test_*.gd file in the project. Tools/test_game.py starts it and checks the result.
## To run some of them, add part of a name: Tools/test_game.py heroes


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var wanted := OS.get_cmdline_user_args()
	var failed := 0
	var count := 0
	for path in _find_tests("res://"):
		var script := load(path) as GDScript
		if script == null or not script.can_instantiate():
			print("FAIL  %s doesn't load" % path)
			failed += 1
			continue
		for method in script.get_script_method_list():
			var title := "%s.%s" % [path.get_file().get_basename(), method.name]
			if not (method.name as String).begins_with("test_") or not _is_wanted(title, wanted):
				continue
			var test := script.new() as NTTest
			test.root = Node3D.new()
			root.add_child(test.root)
			await test.call(method.name)
			test.root.free()
			count += 1
			failed += 0 if test.failures.is_empty() else 1
			print("%s  %s" % ["ok  " if test.failures.is_empty() else "FAIL", title])
			for claim in test.failures:
				print("        not true: %s" % claim)
			for words in test.notes:
				print("        %s" % words)
	print("RESULT %d tests, %d failed" % [count, failed])
	quit(1 if failed > 0 or count == 0 else 0)


func _is_wanted(title: String, wanted: PackedStringArray) -> bool:
	if wanted.is_empty():
		return true
	for part in wanted:
		if title.contains(part):
			return true
	return false


func _find_tests(folder: String) -> PackedStringArray:
	var found: PackedStringArray = []
	for file in DirAccess.get_files_at(folder):
		if file.begins_with("test_") and file.ends_with(".gd") and folder.contains("tests"):
			found.append(folder.path_join(file))
	for child in DirAccess.get_directories_at(folder):
		if not child.begins_with("."):
			found.append_array(_find_tests(folder.path_join(child)))
	return found
