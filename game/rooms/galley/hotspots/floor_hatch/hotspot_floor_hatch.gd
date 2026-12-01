@tool
extends PopochiuHotspot
# An open garbage chute in the floor. The Background prop carries an obstacle shaped like the hole
# (see room_galley.tscn), which cuts it out of the walkable floor, so Dex walks around it.
# Using it is a silly death.
# Verbs from the 9-verb panel call on_<verb>() below; anything without a handler falls back to
# the funny default lines in game/gui/gui_commands.gd.

func _on_click() -> void:
	E.command_fallback()


func _on_right_click() -> void:
	E.command_fallback()


func on_look_at() -> void:
	await C.player.face_clicked()
	await C.player.say("The garbage chute. Straight down to the recycler.")
	await C.player.say("Someone left the hatch open. Again. Probably me.")


func on_close() -> void:
	await Globals.approach()
	await C.player.say("It's rusted open. Has been since the Great Chili Incident.")


func on_push() -> void:
	await on_close()


func on_pull() -> void:
	await on_close()


func on_use() -> void:
	var safe_spot := C.player.position
	await Globals.approach()
	await C.player.say("I'll just take a quick peek down there...")
	G.block()
	Globals.play_sfx("fall")
	var tween := create_tween().set_parallel()
	tween.tween_property(C.player, "position", Vector2(206, 132), 0.35)
	tween.tween_property(C.player, "scale", Vector2(0.1, 0.1), 0.6).set_delay(0.2)
	tween.tween_property(C.player, "modulate", Color(0.2, 0.2, 0.2), 0.6).set_delay(0.2)
	await tween.finished
	C.player.hide()
	G.unblock()
	await Globals.die(
		"YOU HAVE BEEN RECYCLED",
		"The ship thanks you for your contribution to the fuel supply.",
		safe_spot,
		preload("res://game/art/ui/death_chute.png")
	)


func on_pick_up() -> void:
	await Globals.approach()
	await C.player.say("I'm not picking up anything that's been down there.")


func on_talk_to() -> void:
	await C.player.face_clicked()
	await C.player.say("HELLOOOO?")
	await E.wait(0.6)
	await C.player.say("...oooo...ooo...")
	await C.player.say("Great. Even the chute is ignoring me.")
