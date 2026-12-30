extends CanvasLayer

@onready var room_label: Label = $RoomPanel/VBox/RoomLabel
@onready var floor_label: Label = $RoomPanel/VBox/FloorLabel
@onready var time_label: Label = $TimeBadge/TimeLabel
@onready var prompt_panel: PanelContainer = $PromptPanel
@onready var prompt_label: Label = $PromptPanel/PromptLabel
@onready var help_panel: PanelContainer = $HelpPanel

func _ready() -> void:
	prompt_panel.visible = false
	help_panel.visible = false
	var player := get_tree().get_first_node_in_group("player")
	if player != null:
		player.room_changed.connect(_on_room_changed)
		player.prompt_changed.connect(_on_prompt_changed)
	var env_ctrl := get_tree().get_first_node_in_group("environment_controller")
	if env_ctrl != null:
		env_ctrl.time_of_day_changed.connect(_on_time_changed)

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_help"):
		help_panel.visible = not help_panel.visible

func _on_room_changed(room_name: String, fl_label: String) -> void:
	room_label.text = room_name
	floor_label.text = fl_label

func _on_prompt_changed(text: String) -> void:
	if text.is_empty():
		prompt_panel.visible = false
	else:
		prompt_label.text = text
		prompt_panel.visible = true

func _on_time_changed(label: String) -> void:
	time_label.text = "%s  [F]" % label
