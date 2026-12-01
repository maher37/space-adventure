# @popochiu-docs-ignore-class
@tool
extends PopochiuInventoryGrid

@onready var settings: TextureButton = %Settings


#region Godot ######################################################################################
func _ready():
	super()
	
	# Connect to child signals
	settings.pressed.connect(_on_settings_pressed)


#endregion

#region Private ####################################################################################
func _on_settings_pressed() -> void:
	PopochiuUtils.g.gui.settings_requested.emit()


#endregion


# Fix for Popochiu 2.2.1: Godot renames duplicate sibling nodes, so only the first empty slot is
# named exactly "[Empty Slot]00" (the rest become "[Empty Slot]01", "02"...). The addon only looks
# for the exact name, so a second item had nowhere to go. Match the prefix instead.
func _find_first_empty_slot() -> Control:
	for slot: Control in box.get_children():
		if String(slot.name).begins_with("[Empty Slot]"):
			return slot
	return null
