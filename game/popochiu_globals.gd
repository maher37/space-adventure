extends Node
# Game-wide helpers. Available everywhere as `Globals`.
# - die(): silly deaths with a "Try again" rewind
# - approach(): walk to the clicked thing and face it
# - play_music() / play_sfx(): placeholder chiptune audio in game/audio/
# - toggle_map(): the deck map (also on the M key)

const DeathScreen := preload("res://game/death/death_screen.gd")
const MapScreen := preload("res://game/map/map_screen.gd")
const SPACE_BG := preload("res://game/art/ui/death_space.png")

var deaths := 0

var _music := AudioStreamPlayer.new()
var _sfx_players: Array[AudioStreamPlayer] = []
var _map: CanvasLayer


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_music.bus = &"Music"
	add_child(_music)
	for i in 4:
		var p := AudioStreamPlayer.new()
		p.bus = &"Effects"
		add_child(p)
		_sfx_players.append(p)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_M:
		if _map == null and (G.is_blocked or D.current_dialog):
			return  # Don't open the map in the middle of a cutscene or conversation.
		get_viewport().set_input_as_handled()
		toggle_map()


#region Deaths ######################################################################################
## Silly death. Shows the death screen, then puts the player back where they stood before the
## fatal action. Call it only BEFORE changing any game state in that action, so "Try again" is a
## clean rewind.
func die(title: String, joke: String, safe_position: Vector2, background: Texture2D = SPACE_BG) -> void:
	deaths += 1
	_music.stream_paused = true
	play_sfx("death")
	var screen := DeathScreen.new()
	screen.title = title
	screen.joke = joke
	screen.deaths = deaths
	screen.background = background
	G.hide_interface()
	G.block()
	get_tree().root.add_child(screen)
	await screen.try_again_pressed
	play_sfx("click")
	screen.queue_free()
	C.player.teleport_to_position(safe_position)
	C.player.modulate = Color.WHITE
	C.player.rotation = 0.0
	C.player.scale = Vector2.ONE
	C.player.show()
	C.player.face_right()
	_music.stream_paused = false
	G.unblock()
	G.show_interface()
	await C.player.say("Huh. What a weird daydream.")
#endregion


## Walks the player to whatever was clicked and turns to face it.
func approach() -> void:
	await C.player.walk_to_clicked()
	await C.player.face_clicked()


#region Audio #######################################################################################
## Starts a looping music track from game/audio/music_<track_name>.ogg (no-op if already playing).
func play_music(track_name: String) -> void:
	var path := "res://game/audio/music_%s.ogg" % track_name
	if _music.stream and _music.stream.resource_path == path and _music.playing:
		return
	var stream: AudioStreamOggVorbis = load(path)
	stream.loop = true
	_music.stream = stream
	_music.play()


## Plays game/audio/sfx_<sfx_name>.ogg on the Effects bus. Several can overlap.
func play_sfx(sfx_name: String) -> void:
	var path := "res://game/audio/sfx_%s.ogg" % sfx_name
	if not ResourceLoader.exists(path):
		push_warning("Missing sound: " + path)
		return
	for p in _sfx_players:
		if not p.playing:
			p.stream = load(path)
			p.play()
			return
	_sfx_players[0].stream = load(path)
	_sfx_players[0].play()
#endregion


#region Map #########################################################################################
## Opens the deck map, or closes it if it's open.
func toggle_map() -> void:
	if _map:
		_close_map()
		return
	play_sfx("click")
	G.block()
	_map = MapScreen.new()
	_map.closed.connect(_close_map)
	get_tree().root.add_child(_map)


func is_map_open() -> bool:
	return _map != null


func _close_map() -> void:
	if not _map:
		return
	play_sfx("click")
	_map.queue_free()
	_map = null
	G.unblock()
#endregion
