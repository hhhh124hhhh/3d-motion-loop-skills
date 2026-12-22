extends SceneTree
# Optional Godot 4.x static track audit for one trusted imported actor.
# Does not attach the actor to the tree or execute runtime events.
# Usage:
#   godot --headless --path . --script godot_check_3d_library.gd -- res://actor.glb res://lib.tres|- [player/path|-] [clip ...]
var failures := 0

func issue(detail: String) -> void:
	failures += 1
	if failures <= 10:
		printerr("FAIL ", detail)

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		printerr("Usage: -- res://actor.glb res://library.tres|- [player/path|-] [clip ...]")
		quit(2)
		return
	var packed := load(args[0]) as PackedScene
	if not packed or not packed.can_instantiate():
		printerr("Invalid actor ", args[0])
		quit(2)
		return
	var actor := packed.instantiate()
	var ap: AnimationPlayer
	if args.size() > 2 and args[2] != "-":
		ap = actor.get_node_or_null(args[2]) as AnimationPlayer
	else:
		var players := actor.find_children("*", "AnimationPlayer", true, false)
		if actor is AnimationPlayer:
			players.append(actor)
		if players.size() == 1:
			ap = players[0]
	if not ap or not ap.get_node_or_null(ap.root_node):
		printerr("Specify one AnimationPlayer with a valid root_node")
		actor.free()
		quit(2)
		return
	var base := ap.get_node(ap.root_node)
	var lib: AnimationLibrary
	if args[1] == "-":
		if ap.has_animation_library(&""):
			lib = ap.get_animation_library(&"")
	else:
		lib = load(args[1]) as AnimationLibrary
	if not lib or lib.get_animation_list().is_empty():
		printerr("Missing or empty library ", args[1])
		actor.free()
		quit(2)
		return
	for i in range(3, args.size()):
		if not lib.has_animation(args[i]):
			issue("missing required clip " + args[i])
	var tracks := 0
	var keyed := 0
	for clip in lib.get_animation_list():
		var anim := lib.get_animation(clip)
		if not anim or anim.length <= 0.0 or anim.get_track_count() == 0:
			issue("%s empty clip or invalid length" % clip)
			continue
		var usable := false
		for i in anim.get_track_count():
			if not anim.track_is_enabled(i) or anim.track_get_key_count(i) == 0:
				continue
			usable = true
			tracks += 1
			var path := anim.track_get_path(i)
			var node_path := String(path.get_concatenated_names())
			var target := base if node_path.is_empty() else base.get_node_or_null(NodePath(node_path))
			var label := "%s track %d %s" % [clip, i, path]
			if not target:
				issue(label + " missing node")
				continue
			var kind := anim.track_get_type(i)
			var sub := path.get_concatenated_subnames()
			if kind == Animation.TYPE_BLEND_SHAPE:
				if not (target is MeshInstance3D) or not target.mesh or target.find_blend_shape_by_name(sub) < 0:
					issue(label + " missing blend shape")
			elif kind in [Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D, Animation.TYPE_SCALE_3D]:
				keyed += 1
				if not (target is Node3D):
					issue(label + " expected Node3D")
				elif path.get_subname_count() and (not (target is Skeleton3D) or target.find_bone(sub) < 0):
					issue(label + " missing bone")
		if not usable:
			issue("%s has no enabled keys" % clip)
	print("LIBRARY_TRACKS clips=%d active_tracks=%d transforms=%d errors=%d" % [lib.get_animation_list().size(), tracks, keyed, failures])
	actor.free()
	quit(1 if failures else 0)
