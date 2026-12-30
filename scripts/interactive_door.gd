extends Node3D

enum DoorType { HINGED, SLIDING, OVERHEAD }

@export var door_name: String = "Door"
@export var door_type: DoorType = DoorType.HINGED
@export var open_angle_deg: float = 90.0
@export var slide_offset: Vector3 = Vector3(0.92, 0.0, 0.0)
@export var animation_duration: float = 0.45
@export var starts_open: bool = false

@onready var mover: Node3D = $Mover

var is_open: bool = false
var _closed_position: Vector3 = Vector3.ZERO
var _closed_rotation: Vector3 = Vector3.ZERO
var _tween: Tween = null

func _ready() -> void:
	if mover == null:
		mover = self
	_closed_position = mover.position
	_closed_rotation = mover.rotation
	is_open = starts_open
	set_open_instant(is_open)

func get_prompt() -> String:
	var verb := "Close" if is_open else "Open"
	return "[E] %s %s" % [verb, door_name]

func interact() -> void:
	toggle()

func toggle() -> void:
	set_open(not is_open)

func set_open(open_state: bool) -> void:
	is_open = open_state
	if _tween != null and _tween.is_valid():
		_tween.kill()
	_tween = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	match door_type:
		DoorType.HINGED:
			var target_rot := _closed_rotation + Vector3(0.0, deg_to_rad(open_angle_deg if is_open else 0.0), 0.0)
			_tween.tween_property(mover, "rotation", target_rot, animation_duration)
		DoorType.SLIDING, DoorType.OVERHEAD:
			var target_pos := _closed_position + (slide_offset if is_open else Vector3.ZERO)
			_tween.tween_property(mover, "position", target_pos, animation_duration)

func set_open_instant(open_state: bool) -> void:
	is_open = open_state
	if _tween != null and _tween.is_valid():
		_tween.kill()
	if mover == null:
		return
	match door_type:
		DoorType.HINGED:
			mover.rotation = _closed_rotation + Vector3(0.0, deg_to_rad(open_angle_deg if is_open else 0.0), 0.0)
		DoorType.SLIDING, DoorType.OVERHEAD:
			mover.position = _closed_position + (slide_offset if is_open else Vector3.ZERO)
