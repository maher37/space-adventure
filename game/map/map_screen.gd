extends CanvasLayer
# Deck map of the ship. Open with the M key or by looking at / using the Ship Map item.
# Rooms are listed in ROOMS; "known" rooms show their name, the rest show "???".
# Click anywhere, or press M or Esc, to close.

signal closed

const FONT := preload("res://game/gui/fonts/monkeyisland_1991.ttf")

# name, rect in map pixels (320x200 screen), room id it represents (or "" if not built yet).
const ROOMS := [
	["BRIDGE", Rect2(40, 40, 70, 40), "bridge"],
	["GALLEY", Rect2(120, 40, 80, 40), "Galley"],
	["AIRLOCK", Rect2(210, 40, 40, 40), "airlock"],
	["???", Rect2(120, 100, 80, 34), ""],
	["???", Rect2(40, 100, 70, 34), ""],
	["???", Rect2(210, 100, 70, 34), ""],
]

var _blink := 0.0
var _canvas: Control


func _ready() -> void:
	layer = 90
	_canvas = Control.new()
	_canvas.set_anchors_preset(Control.PRESET_FULL_RECT)
	_canvas.mouse_filter = Control.MOUSE_FILTER_STOP
	_canvas.draw.connect(_draw_map)
	_canvas.gui_input.connect(_on_gui_input)
	add_child(_canvas)
	Cursor.unblock()
	Cursor.show_cursor("normal", true)


func _process(delta: float) -> void:
	_blink += delta
	_canvas.queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and event.keycode in [KEY_M, KEY_ESCAPE]:
		get_viewport().set_input_as_handled()
		closed.emit()


func _on_gui_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		closed.emit()


func _draw_map() -> void:
	var c := _canvas
	c.draw_rect(Rect2(0, 0, 320, 200), Color("0b1020"))
	# Blueprint grid.
	for x in range(0, 320, 10):
		c.draw_line(Vector2(x, 0), Vector2(x, 200), Color(0.2, 0.35, 0.6, 0.25))
	for y in range(0, 200, 10):
		c.draw_line(Vector2(0, y), Vector2(320, y), Color(0.2, 0.35, 0.6, 0.25))
	c.draw_string(FONT, Vector2(16, 22), "SHIP DECK PLAN", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("ffd27a"))
	# Ship hull outline.
	c.draw_polyline(PackedVector2Array([
		Vector2(30, 32), Vector2(260, 32), Vector2(300, 86), Vector2(260, 142), Vector2(30, 142), Vector2(30, 32)
	]), Color("7fe8ff"), 1.0)
	c.draw_line(Vector2(30, 90), Vector2(290, 90), Color("7fe8ff", 0.5))
	c.draw_string(FONT, Vector2(34, 98), "LOWER DECK", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color("7fe8ff", 0.6))
	var here: String = R.current.script_name if R.current else ""
	for room in ROOMS:
		var rect: Rect2 = room[1]
		var is_here: bool = room[2] == here
		var fill := Color("23406b") if room[2] != "" else Color("141c30")
		if is_here:
			fill = Color("2f6f5a")
		c.draw_rect(rect, fill)
		c.draw_rect(rect, Color("7fe8ff"), false, 1.0)
		c.draw_string(FONT, rect.position + Vector2(4, 12), room[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color.WHITE)
		if room[0] == "BRIDGE" and not R.Galley.state.bridge_unlocked:
			c.draw_string(FONT, rect.position + Vector2(4, 24), "(locked)", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color("ff8080"))
		if is_here and fmod(_blink, 1.0) < 0.6:
			var dot := rect.position + Vector2(rect.size.x / 2, rect.size.y - 10)
			c.draw_circle(dot, 3, Color("ffd27a"))
			c.draw_string(FONT, dot + Vector2(6, 3), "YOU", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color("ffd27a"))
	# The garbage chute links the galley to the deck below.
	c.draw_dashed_line(Vector2(185, 80), Vector2(185, 100), Color("ffd27a"), 1.0, 2.0)
	c.draw_string(FONT, Vector2(190, 96), "chute", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color("ffd27a", 0.8))
	c.draw_string(FONT, Vector2(16, 186), "Click anywhere or press M to close", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(1, 1, 1, 0.6))
