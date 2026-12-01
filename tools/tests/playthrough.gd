extends RefCounted
# Full playthrough of room one, using real mouse clicks on the 9-verb panel.
# Run: DEV_DRIVER=res://tools/tests/playthrough.gd xvfb-run godot --path .
# Prints PASS/FAIL lines and saves screenshots to DEV_SHOT_DIR.

# Verb buttons, in game pixels (320x200 screen).
const VERB := {
	"open": Vector2(20, 158), "pick_up": Vector2(63, 158), "push": Vector2(106, 158),
	"close": Vector2(20, 174), "look_at": Vector2(63, 174), "pull": Vector2(106, 174),
	"give": Vector2(20, 190), "talk_to": Vector2(63, 190), "use": Vector2(106, 190),
}
const SPOT := {
	"couch": Vector2(160, 88), "nickel": Vector2(245, 127), "vending": Vector2(113, 70),
	"button": Vector2(237, 58), "door": Vector2(63, 70), "window": Vector2(160, 40),
	"hatch": Vector2(206, 128),
}
# The hole in the floor (slightly shrunk so brushing the edge doesn't count).
const HOLE := [Vector2(178, 118), Vector2(234, 118), Vector2(237, 136), Vector2(175, 136)]

var d: Node
var failures := 0
var walked_into_hole := false


func run(driver: Node) -> void:
	d = driver
	await d.wait(1.0)
	await advance()  # Intro lines.
	await d.shot("01_start")
	check("music playing", Globals._music.playing)
	check("ship map in inventory", I.ShipMap.in_inventory)

	# Plain left click (no verb) on an object = Look at.
	await d.click(SPOT.window)
	await d.wait(0.6)
	var said := _speech_text()
	await d.shot("02_left_click_looks")
	check("left click looks at window (said: %s)" % said, "Space" in said)
	await advance()
	check("verb back to Walk to", E.current_command == NineVerbCommands.Commands.WALK_TO)

	# Deck map on the M key, closed by a click.
	await _press_key(KEY_M)
	await d.wait(0.5)
	check("map opens with M", Globals.is_map_open())
	await d.shot("03_map")
	await d.click(Vector2(160, 100))
	await d.wait(0.3)
	check("map closes on click", not Globals.is_map_open())

	await act("pull", SPOT.couch, "04_search_couch")
	check("couch searched", R.Galley.state.couch_searched)
	check("nickel visible", R.Galley.get_prop("SpaceNickel").visible)

	walked_into_hole = false
	await act("pick_up", SPOT.nickel)
	check("nickel in inventory", I.SpaceNickel.in_inventory)
	check("Dex walked around the chute, not over it", not walked_into_hole)
	await d.shot("05_have_nickel")

	# Silly death #1: the big red button.
	var before_push := C.player.position
	await d.click(VERB.push)
	await d.click(SPOT.button)
	await advance(10.0, true)
	await d.wait(1.0)
	await _check_death_screen("button", "06_death_button")
	check("player back where he stood after rewind", C.player.visible and C.player.position.distance_to(before_push) < 1.0)
	check("nickel kept after rewind", I.SpaceNickel.in_inventory)

	# Silly death #2: the garbage chute.
	await d.click(VERB.use)
	await d.click(SPOT.hatch)
	await advance(10.0, true)
	await d.wait(1.0)
	await _check_death_screen("chute", "07_death_chute")
	check("player visible after chute rewind", C.player.visible and C.player.scale == Vector2.ONE)

	# Talk to the vending machine and pick the keycard question.
	await act("talk_to", SPOT.vending)
	await d.wait(0.5)
	await d.shot("08_dialog_options")
	await _choose_dialog_option("Why is there a keycard")
	await advance()
	await _choose_dialog_option("Bye")
	await advance()

	# Use nickel on the machine.
	await d.click(VERB.use)
	await _click_item(I.SpaceNickel)
	await d.click(SPOT.vending)
	await advance(15.0)
	check("keycard bought", R.Galley.state.keycard_bought and I.Keycard.in_inventory)
	check("nickel spent", not I.SpaceNickel.in_inventory)
	await d.shot("09_have_keycard")

	# Use keycard on the bridge door.
	await d.click(VERB.use)
	await _click_item(I.Keycard)
	await d.click(SPOT.door)
	await advance(15.0)
	check("bridge unlocked", R.Galley.state.bridge_unlocked)
	await d.shot("10_end")

	print("RESULT ", "PASS" if failures == 0 else "FAIL (%d)" % failures, " deaths=", Globals.deaths)


func act(verb: String, target: Vector2, shot_name := "") -> void:
	await d.click(VERB[verb])
	await d.click(target)
	if shot_name:
		await d.wait(1.5)
		await d.shot(shot_name)
	await advance()


# Checks the death screen is up with a visible cursor, then clicks "Try again" like a player.
func _check_death_screen(label: String, shot_name: String) -> void:
	var try_again := _find_button("Try again")
	check("death screen shown (%s)" % label, try_again != null)
	var cur: Node2D = Cursor.main_cursor
	check("cursor visible on death screen (%s)" % label, cur.is_visible_in_tree())
	await d.shot(shot_name)
	if try_again:
		var r := try_again.get_global_rect()
		await d.click(r.get_center())
		await d.wait(0.3)
		check("Try again works by clicking (%s)" % label, _find_button("Try again") == null)
	await advance()


# Clicks through speech until nothing is talking and the game is idle.
func advance(timeout := 12.0, stop_on_death := false) -> void:
	var end := Time.get_ticks_msec() + int(timeout * 1000)
	var idle_since := -1
	var last_pos := C.player.position
	while Time.get_ticks_msec() < end:
		if Geometry2D.is_point_in_polygon(C.player.position, PackedVector2Array(HOLE)) and C.player.scale == Vector2.ONE:
			walked_into_hole = true  # Full-size Dex inside the hole = he walked over it.
		if stop_on_death and _find_button("Try again"):
			return
		if _text_showing():
			idle_since = -1
			await d.wait(0.25)
			await d.click(Vector2(160, 10))
			continue
		if C.player.position != last_pos or C.player._is_talking:
			last_pos = C.player.position
			idle_since = -1
		elif idle_since < 0:
			idle_since = Time.get_ticks_msec()
		elif Time.get_ticks_msec() - idle_since > 900:
			return
		await d.wait(0.05)


func _speech_labels() -> Array:
	var out := []
	for n in d.get_tree().root.find_children("*", "RichTextLabel", true, false):
		var p: Node = n.get_parent()
		if not (p.name.begins_with("Dialog") or p.name == "SystemText"):
			continue  # Skip hover labels; only speech and system messages wait for a click.
		if n.is_visible_in_tree() and p is Control and p.modulate.a > 0.0 and n.get_parsed_text().strip_edges() != "":
			out.append(n)
	return out


func _text_showing() -> bool:
	return not _speech_labels().is_empty()


func _speech_text() -> String:
	var parts := []
	for n in _speech_labels():
		parts.append(n.get_parsed_text().strip_edges())
	return " | ".join(parts)


func _find_button(text: String) -> Button:
	for b in d.get_tree().root.find_children("*", "Button", true, false):
		if b.is_visible_in_tree() and text in b.text:
			return b
	return null


func _click_item(item: Control) -> void:
	await d.click(item.get_global_rect().get_center())


func _press_key(key: Key) -> void:
	for pressed in [true, false]:
		var e := InputEventKey.new()
		e.keycode = key
		e.physical_keycode = key
		e.pressed = pressed
		Input.parse_input_event(e)
		await d.get_tree().process_frame


func _choose_dialog_option(prefix: String) -> void:
	await d.wait(0.6)
	# Click the option the way a player would: find its on-screen line in the dialog menu.
	for n in d.get_tree().root.find_children("*", "", true, false):
		if not (n is Control and n.is_visible_in_tree() and "DialogMenu" in str(n.get_path())):
			continue
		var t: String = n.get_parsed_text() if n is RichTextLabel else str(n.get("text"))
		if t.begins_with(prefix):
			var r: Rect2 = n.get_global_rect()
			await d.click(r.position + Vector2(min(r.size.x, 40) / 2.0, r.size.y / 2.0))
			return
	check("dialog option '%s' found" % prefix, false)


func check(label: String, ok: bool) -> void:
	print("PASS " if ok else "FAIL ", label)
	if not ok:
		failures += 1
